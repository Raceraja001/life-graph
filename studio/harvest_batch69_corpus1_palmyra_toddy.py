#!/usr/bin/env python3
"""
Harvester: Batch 69 Corpus 1 - Ancient Tamil Palm Toddy Tapping, Fermentation & Spathe Husbandry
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
        "slug": "technology-palmyra-spathe-bruising-earthen-pot-hanging-and-lime-slaking",
        "file": "technology-palmyra-spathe-bruising-earthen-pot-hanging-and-lime-slaking.md",
        "category": "technology",
        "name_en": "Palmyra Spathe Bruising, Earthen Pot Hanging & Lime-Slaking Technology",
        "name_ta": "பனைப் பாளை நசுக்குதல், மண்பானை கட்டுதல் மற்றும் சுண்ணப் பூச்சுத் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "Specialized tapping of the palmyra palm (Borassus flabellifer): the climber ascends the bare 20 to 30 metre trunk with a leather foot-loop (thallu) binding both ankles, beats the young inflorescence spathe (paalai) for several days with a wooden bone-crusher mallet (thadukattai) to bruise the tissue and induce phloem sap flow, then shaves a thin slice from the spathe tip every morning and evening with a razor-sharp tapping knife (paalai kathi) to renew the bleeding wound, and hangs an earthen pot over the cut end; the pot interior is either coated with slaked shell lime (chunam) to arrest fermentation and yield sweet neera (pathani), or left unlimed so the sap turns into natural toddy.",
        "summary_ta": "பனை மரத்தில் (Borassus flabellifer) சிறப்புப் பாளை சீவும் தொழில்நுட்பம்: பனையேறி இரு கணுக்கால்களையும் இணைக்கும் தோல் தளையை (தள்ளு) மாட்டி 20 முதல் 30 மீட்டர் உயர வெறுங்கடையில் ஏறி, இளம் பாளையைச் சில நாட்கள் மரத் தடுக்கட்டையால் அடித்து நசுக்கிப் புளோயம் சாற்றோட்டத்தைத் தூண்டி, பின் கூர்மையான பாளைக் கத்தியால் காலையும் மாலையும் பாளை நுனியை மெல்லியதாகச் சீவி, வெட்டு முனையில் மண்பானையைக் கட்டுதல்; பானையின் உட்புறம் சிப்பிச் சுண்ணாம்பு பூசினால் நொதித்தல் தடுக்கப்பட்டு இனிய பதநீர் கிடைக்கும், சுண்ணாம்பு பூசாவிட்டால் சாறு இயற்கைக் கள்ளாக மாறும்.",
        "sources": [
            "Palmyra Palm: Tapping Practices of Tamil Nadu (Khadi and Village Industries Commission)",
            "Tinnevelly District Gazetteer (Pate, 1917)",
            "Oral Testimony of Sayalgudi Panai Eri Climbers"
        ],
        "content": "# Palmyra Spathe Bruising, Earthen Pot Hanging & Lime-Slaking Technology\n\nTapping the **palmyra** (*Borassus flabellifer*, பனை) is a daily climb, a daily wound and a daily choice between sweet **pathani** and sour **kallu**.\n\n### 1. The Climb (*தள்ளு*)\n- The climber slips a figure-of-eight **thallu** of leather or palmyra fibre over both ankles, hugs the bare 20 to 30 metre trunk and frog-walks upward, the loop gripping the bark.\n\n### 2. Bruising the Spathe (*பாளை நசுக்குதல்*)\n- The young flowering **paalai** (spathe) is beaten and squeezed for several days with a wooden **thadukattai**, the bone-crusher mallet, so that its tissue softens and the **phloem sap** begins to flow.\n\n### 3. Daily Slicing (*பாளை சீவுதல்*)\n- Each morning and evening a paper-thin slice is shaved off the tip with the razor-edged **paalai kathi**, reopening the wound so the sap keeps bleeding.\n\n### 4. The Pot and the Lime (*சுண்ணம்*)\n- An earthen pot is tied over the cut end. If its inside is smeared with slaked **shell lime (chunam)**, the alkali stops yeasts and the sap stays sweet **neera / pathani**. Left unlimed, the same sap ferments into **toddy** by noon.\n"
    },
    {
        "slug": "technology-wild-yeast-toddy-fermentation-and-distillation-dynamics",
        "file": "technology-wild-yeast-toddy-fermentation-and-distillation-dynamics.md",
        "category": "technology",
        "name_en": "Wild-Yeast Toddy Fermentation & Distillation Dynamics",
        "name_ta": "காட்டு ஈஸ்ட் கள் நொதித்தல் மற்றும் காய்ச்சி வடித்தல் இயக்கவியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "Spontaneous fermentation of palmyra toddy without any added starter: sucrose-rich palmyra sap dripping into unlined terracotta pots is inoculated by resident epiphytic wild yeasts (Saccharomyces cerevisiae) and lactic bacteria living on the spathe, the pot walls and the tapper's knife; warmed by the tropical sun on the tree, the sap turns into bubbling, frothy, mildly alcoholic palm wine (kallu, about 4 to 6 percent ABV) within a few hours, and in later centuries this wine was boiled in earthenware retort stills whose vapour was condensed in a cooled receiving pot to give high-proof distilled palm spirit (arakku, arrack).",
        "summary_ta": "எந்தத் துவக்க ஊறலும் சேர்க்காமல் பனங்கள் தானே நொதித்தல்: சுண்ணாம்பு பூசாத சுடுமண் பானைகளில் சொட்டும் சுக்ரோஸ் நிறைந்த பனைச்சாற்றில் பாளை, பானைச் சுவர், பனையேறியின் கத்தி ஆகியவற்றில் வாழும் காட்டு ஈஸ்ட்டுகளும் (Saccharomyces cerevisiae) லாக்டிக் பாக்டீரியாக்களும் கலந்து, மரத்தின் மேல் வெப்ப மண்டல வெயிலில் சில மணி நேரத்தில் நுரைத்துப் பொங்கும் மிதமான போதையுள்ள பனங்கள்ளாக (4 முதல் 6 சதவீத ஆல்கஹால்) மாறுதல்; பிற்காலத்தில் இக்கள்ளை மண் வடிகலன்களில் காய்ச்சி ஆவியைக் குளிர்ந்த பானையில் சுருக்கி அதிகச் செறிவுள்ள சாராயம் (அரக்கு) வடித்தல்.",
        "sources": [
            "Journal of Applied Microbiology, Microbial Ecology of Palm Wine Fermentation",
            "Tamil Nadu Abkari Records, Board of Revenue Proceedings",
            "Oral Testimony of Ramanathapuram Toddy Tappers"
        ],
        "content": "# Wild-Yeast Toddy Fermentation & Distillation Dynamics\n\nNo tapper ever adds yeast. **Kallu** (கள்) makes itself.\n\n### 1. Wild Inoculation (*காட்டு ஈஸ்ட்*)\n- Palmyra sap is sweet with **sucrose**. Falling into an **unlined terracotta pot**, it picks up **epiphytic wild yeasts**, chiefly ***Saccharomyces cerevisiae***, and **lactic bacteria** that live on the spathe, in the porous pot walls and on the knife.\n\n### 2. Fermenting in the Sun (*நுரைக்கும் கள்*)\n- Hanging in the **tropical sun**, the pot warms and fermentation races. Within a few hours the sap is **bubbling and frothy**, giving a mildly alcoholic palm wine of about **4 to 6 percent ABV**.\n\n### 3. Distilling Arakku (*காய்ச்சி வடித்தல்*)\n- Toddy was later boiled in **earthenware retorts**; the alcohol vapour rose through a pipe into a pot cooled with water, where it **condensed** into clear, **high-proof spirit**, the **arakku** (arrack) of the coast.\n"
    },
    {
        "slug": "artifact-palmyra-leather-climbing-straps-bone-mallets-and-toddy-pots",
        "file": "artifact-palmyra-leather-climbing-straps-bone-mallets-and-toddy-pots.md",
        "category": "artifact",
        "name_en": "Palmyra Leather Climbing Straps, Bone Mallets & Toddy Pots",
        "name_ta": "பனை ஏறும் தோல் வார்ப்புகள், எலும்பு மரக்கட்டைகள் மற்றும் கள் கலயங்கள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "The traditional palmyra climber's kit: cured ox-hide or twisted palmyra-fibre foot thongs (thallu, kaal-vilangu) that bind the ankles, a thick protective leather chest guard against the rough trunk, hardwood spathe-bruising mallets, curved crescent tapping knives carried in a wooden scabbard tied at the waist, and porous spherical terracotta sap-collecting pots (kudam, kalayam) hung from the spathe and lowered on a rope.",
        "summary_ta": "பாரம்பரியப் பனையேறியின் கருவித் தொகுப்பு: கணுக்கால்களைப் பிணைக்கும் பதனிட்ட மாட்டுத் தோல் அல்லது முறுக்கிய பனை நார்க் கால் தளைகள் (தள்ளு, கால் விலங்கு), சொரசொரப்பான மரக்கடையிலிருந்து மார்பைக் காக்கும் தடித்த தோல் மார்புக் கவசம், வைரமரப் பாளை அடிக்கும் கட்டைகள், இடுப்பில் கட்டிய மர உறையில் வைக்கப்படும் பிறை வடிவ வளைந்த பாளைக் கத்திகள், பாளையில் கட்டப்பட்டுக் கயிற்றால் இறக்கப்படும் நுண்துளையுள்ள உருண்டை மண் கலயங்கள் (குடம், கலயம்).",
        "sources": [
            "Government Museum Chennai, Ethnology Gallery: Tapper's Implements",
            "Thurston, Castes and Tribes of Southern India (Shanan entry)",
            "Oral Testimony of Sayalgudi Panai Eri Climbers"
        ],
        "content": "# Palmyra Leather Climbing Straps, Bone Mallets & Toddy Pots\n\nA palmyra climber goes up with everything he needs strapped to his body.\n\n### 1. Foot Thongs (*தள்ளு, கால் விலங்கு*)\n- The **thallu** or **kaal-vilangu** is a loop of **cured ox-hide** or twisted **palmyra fibre** binding the two ankles, so the feet grip the trunk as one.\n\n### 2. Chest Guard (*மார்புக் கவசம்*)\n- A thick **leather chest guard** protects the climber's chest and arms from the rough, ringed trunk.\n\n### 3. Mallet and Knife (*கட்டை, பாளைக் கத்தி*)\n- A **hardwood spathe mallet** bruises the flower stalk; a **curved crescent knife** rides in a **wooden scabbard** at the waist.\n\n### 4. Toddy Pots (*குடம், கலயம்*)\n- Porous, round **terracotta pots** (*kudam, kalayam*) are tied below the spathe and lowered full on a rope.\n"
    },
    {
        "slug": "artifact-effervescent-fresh-kallu-toddy-and-calcium-stabilized-pathani",
        "file": "artifact-effervescent-fresh-kallu-toddy-and-calcium-stabilized-pathani.md",
        "category": "artifact",
        "name_en": "Effervescent Fresh Kallu Toddy & Calcium-Stabilized Pathani",
        "name_ta": "நுரைபொங்கும் புதுக் கள் மற்றும் சுண்ணம் பூசிய பதநீர்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "The two drinks lowered from the palmyra at dawn: milky-white, effervescent fresh toddy with a sweet-tart yeasty tang, drunk straight from folded palmyra leaf cups (kottan, thonnai) at the foot of the tree before the sun sours it, and sweet, cooling, unfermented pathani stabilized by calcium hydroxide lime in the pot, rich in minerals such as potassium, calcium and iron and in B-complex vitamins, prized as a summer tonic.",
        "summary_ta": "விடியலில் பனையிலிருந்து இறக்கப்படும் இரு பானங்கள்: வெயில் புளிக்க வைக்கும் முன் மரத்தடியிலேயே மடித்த பனையோலைக் குடைகளில் (கொட்டான், தொன்னை) அருந்தப்படும் இனிப்பும் புளிப்பும் கலந்த ஈஸ்ட் மணமுள்ள பால் வெண்மையான நுரைபொங்கும் புதுக் கள்; பானையில் பூசிய கால்சியம் ஹைட்ராக்சைடு சுண்ணாம்பால் நொதிக்காமல் காக்கப்பட்ட இனிய, குளிர்ச்சியான, பொட்டாசியம், கால்சியம், இரும்பு போன்ற கனிமங்களும் பி-வைட்டமின்களும் நிறைந்த கோடைக் கால ஊட்டப் பானமான பதநீர்.",
        "sources": [
            "Tamil Nadu Palm Products Development Board, Neera Nutrition Reports",
            "Food Chemistry, Nutritional Composition of Borassus Sap",
            "Oral Testimony of Sayalgudi Pathani Sellers"
        ],
        "content": "# Effervescent Fresh Kallu Toddy & Calcium-Stabilized Pathani\n\nAt first light two kinds of pot come down the palmyra.\n\n### 1. Fresh Kallu (*புதுக் கள்*)\n- From the **unlimed** pot comes **milky-white, effervescent** toddy, fizzing with live yeast, **sweet-tart** and **yeasty**. It is drunk at once from a **folded palmyra leaf cup** (*kottan, thonnai*), because by afternoon the sun turns it sour.\n\n### 2. Pathani (*பதநீர்*)\n- From the **limed** pot comes **pathani**, clear and sweet. The **calcium hydroxide** keeps it **unfermented**; it is drunk chilled as a **cooling** summer drink.\n\n### 3. Nourishment (*ஊட்டச்சத்து*)\n- Pathani carries **minerals** (potassium, calcium, iron) and **B-complex vitamins**, and is boiled down for palm jaggery when not drunk.\n"
    },
    {
        "slug": "concept-heterofermentative-ethanol-acetic-acid-microbiology-in-toddy",
        "file": "concept-heterofermentative-ethanol-acetic-acid-microbiology-in-toddy.md",
        "category": "concept",
        "name_en": "Heterofermentative Ethanol & Acetic Acid Microbiology in Toddy",
        "name_ta": "பலபடித்தான எத்தனால் மற்றும் அசிட்டிக் அமில நுண்ணுயிரியல் இயக்கவியல்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Biphasic fermentation kinetics of unpasteurized palm sap: in the first phase budding Saccharomyces and fission Schizosaccharomyces yeasts invert sucrose and ferment the hexoses into ethanol and carbon dioxide, giving the alcoholic peak; in the second phase aerobic acetic acid bacteria, Acetobacter and Gluconobacter, oxidize the ethanol through acetaldehyde into acetic acid, so that toddy kept a day turns into sour toddy and finally into palm vinegar.",
        "summary_ta": "பதப்படுத்தாத பனைச்சாற்றின் இருகட்ட நொதித்தல் இயக்கவியல்: முதல் கட்டத்தில் மொட்டு விடும் Saccharomyces, பிளவுறும் Schizosaccharomyces ஈஸ்ட்டுகள் சுக்ரோஸைப் பிரித்து எத்தனாலாகவும் கார்பன் டைஆக்சைடாகவும் மாற்றி ஆல்கஹால் உச்சத்தைத் தருகின்றன; இரண்டாம் கட்டத்தில் காற்றுள்ள சூழலில் Acetobacter, Gluconobacter அசிட்டிக் அமில பாக்டீரியாக்கள் எத்தனாலை அசிட்டால்டிஹைடு வழியாக அசிட்டிக் அமிலமாக ஆக்சிஜனேற்றம் செய்வதால் ஒரு நாள் வைத்த கள் புளித்த கள்ளாகவும் இறுதியில் பனங்காடியாகவும் (வினிகர்) மாறுகிறது.",
        "sources": [
            "International Journal of Food Microbiology, Succession of Yeasts and Acetic Acid Bacteria in Palm Wine",
            "Central Food Technological Research Institute, Toddy Microbiology Studies",
            "Oral Testimony of Ramanathapuram Toddy Tappers"
        ],
        "content": "# Heterofermentative Ethanol & Acetic Acid Microbiology in Toddy\n\nToddy is never still; it is a **two-phase** microbial relay.\n\n### 1. Alcoholic Phase (*எத்தனால் கட்டம்*)\n- **Saccharomyces** (budding) and **Schizosaccharomyces** (fission) yeasts invert the sap's **sucrose** and ferment the hexoses: sugar becomes **ethanol + CO2**. This is the fizzing, strongest toddy.\n\n### 2. Acetic Phase (*அசிட்டிக் கட்டம்*)\n- As sugar runs out and air enters, **Acetobacter** and **Gluconobacter** take over and **oxidize ethanol** via acetaldehyde into **acetic acid**.\n\n### 3. Sour Toddy and Vinegar (*புளித்த கள், பனங்காடி*)\n- A day-old pot is **sour toddy**; left longer it becomes **palm vinegar**, used for pickling.\n"
    },
    {
        "slug": "concept-ramanathapuram-arid-littoral-palmyra-belt-and-groundwater-terroir",
        "file": "concept-ramanathapuram-arid-littoral-palmyra-belt-and-groundwater-terroir.md",
        "category": "concept",
        "name_en": "Ramanathapuram Arid Littoral Palmyra Belt & Groundwater Terroir",
        "name_ta": "ராமநாதபுரம் வறண்ட கடற்கரை பனைமண்டலம் மற்றும் நிலத்தடி நீர் சூழலியல்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "Edaphic and climatic terroir of the rainshadow coastal plains of southern Tamil Nadu around Sayalgudi, Thoothukudi and Ramanathapuram: lying in the lee of the Western Ghats and missing the southwest monsoon, the plain has deep sandy soils over saline aquifers, which the massive taproot and fibrous root systems of Borassus flabellifer reach to draw water, so the palms keep producing dense, mineral-rich sap with high sugar Brix even in years of severe drought when field crops fail.",
        "summary_ta": "சாயல்குடி, தூத்துக்குடி, ராமநாதபுரம் சுற்றியுள்ள தென் தமிழக மழைமறைவுக் கடற்கரைச் சமவெளிகளின் மண்-காலநிலைச் சூழல்: மேற்குத் தொடர்ச்சி மலையின் மறைவில் தென்மேற்குப் பருவமழை கிடைக்காத இச்சமவெளியில் உவர் நிலத்தடி நீர்த்தேக்கங்களின் மேல் ஆழமான மணல் மண் உள்ளது; பனையின் பெரிய ஆணிவேர், சல்லிவேர் அமைப்புகள் அந்நீரை எட்டி உறிஞ்சுவதால், வயற்பயிர்கள் கருகும் கடும் வறட்சி ஆண்டுகளிலும் பனைகள் அதிகச் சர்க்கரைச் செறிவும் கனிமச் செறிவும் உள்ள அடர்த்தியான சாற்றைத் தொடர்ந்து தருகின்றன.",
        "sources": [
            "Ramanathapuram District Gazetteer",
            "Central Ground Water Board, Aquifer Mapping of Ramanathapuram District",
            "Tamil Nadu Agricultural University, Palmyra Research Station Reports (Killikulam)"
        ],
        "content": "# Ramanathapuram Arid Littoral Palmyra Belt & Groundwater Terroir\n\nThe far southern coast is the driest land in Tamil Nadu, and the richest in palmyra.\n\n### 1. Rainshadow Plain (*மழைமறைவுச் சமவெளி*)\n- **Sayalgudi, Thoothukudi and Ramanathapuram** lie in the **rainshadow** of the Western Ghats; the southwest monsoon passes them by and only a short northeast monsoon falls.\n\n### 2. Sand over Saline Water (*உவர் நீர்த்தேக்கம்*)\n- Under **deep sandy soils** lie **saline aquifers**. Most crops cannot use this water, but the palmyra's **massive taproot** and dense fibrous roots reach down to it.\n\n### 3. Sap in Drought (*வறட்சியில் சாறு*)\n- So the palm keeps yielding **dense, mineral-rich sap** with a **high sugar Brix** even in **severe drought**, and became the lifeline of the coastal palai.\n"
    },
    {
        "slug": "concept-sangam-toddy-drinking-rituals-heroic-feasting-and-warrior-hospitality",
        "file": "concept-sangam-toddy-drinking-rituals-heroic-feasting-and-warrior-hospitality.md",
        "category": "concept",
        "name_en": "Sangam Toddy-Drinking Rituals, Heroic Feasting & Warrior Hospitality",
        "name_ta": "சங்க காலக் கள் குடித்தல் சடங்குகள், வீர விருந்தோம்பல் மற்றும் பாணர் மகிழ்வு",
        "era": "Sangam Era",
        "year_start": -300,
        "year_end": 300,
        "thinai": "palai",
        "summary_en": "Cultural anthropology of toddy in the Sangam epoch: kings and chieftains poured brimming cups of clear, scented wine (theeral, naravu) with their own hands for wandering bards (panar) and battle-tested warriors, before the karanthai expeditions to recover raided cattle and at the victory feasts that followed, and the poets recorded this pouring of wine as the highest mark of royal affection and munificence.",
        "summary_ta": "சங்க காலத்தில் கள்ளின் பண்பாட்டு மானிடவியல்: மன்னர்களும் குறுநில மன்னர்களும் தம் கையாலேயே நிறைந்த கிண்ணங்களில் தெளிந்த மணமுள்ள தேறலையும் நறவையும் அலைந்து திரியும் பாணர்களுக்கும் போரில் தேர்ந்த வீரர்களுக்கும் ஊற்றினர்; கவர்ந்த ஆநிரைகளை மீட்கும் கரந்தைப் போருக்கு முன்னும் அதன் பின் நடக்கும் வெற்றி விருந்துகளிலும் இது நிகழ்ந்தது; இவ்வாறு கள் வார்த்தலைப் புலவர்கள் அரசனின் அன்புக்கும் கொடைக்கும் உயர்ந்த அடையாளமாகப் பதிவு செய்தனர்.",
        "sources": [
            "Purananooru (Karanthai and Padan Thinai Poems)",
            "Tolkappiyam, Purathinaiyiyal",
            "Hart, The Poems of Ancient Tamil: Their Milieu and Their Sanskrit Counterparts"
        ],
        "content": "# Sangam Toddy-Drinking Rituals, Heroic Feasting & Warrior Hospitality\n\nIn Sangam Tamil country, the **cup of toddy** was a royal gift.\n\n### 1. Clear Wine (*தேறல், நறவு*)\n- The finest drink was **theeral**, clear, strained and **scented**, and **naravu**, the sweet wine; ordinary kal was for the village.\n\n### 2. The Chief Pours (*வார்த்தல்*)\n- A generous chief poured **brimming cups** with his own hand for the **panar** bards and for his **warriors**. To be served this way was the highest sign of the king's **affection and munificence**.\n\n### 3. Karanthai and Victory (*கரந்தை, வெற்றி விருந்து*)\n- Before the **karanthai** raid to win back stolen cattle, warriors drank together; after victory the **feast** of meat and wine rewarded them, with the bards singing.\n"
    },
    {
        "slug": "institution-sayalgudi-traditional-toddy-tappers-guilds-and-palmyra-councils",
        "file": "institution-sayalgudi-traditional-toddy-tappers-guilds-and-palmyra-councils.md",
        "category": "institution",
        "name_en": "Sayalgudi Traditional Toddy-Tappers Guilds & Palmyra Councils",
        "name_ta": "சாயல்குடி பாரம்பரிய பனைத் தொழிலாளர் கூட்டமைப்புகள் மற்றும் பனைப் பஞ்சாயத்துகள்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "Collective institutions of palmyra tapping along the Sayalgudi coastal littoral: hereditary tapper communities of the Sanar (Nadar) clans, customary tree-tenure under which named palms or groves were leased or held by tapper families with fixed harvesting boundaries, village palmyra councils that settled disputes over trees and sap shares, community climbing cooperatives that pooled labour in the tapping season, and historical trade networks that carried palm sugar, toddy and palmyra timber to the coastal ports.",
        "summary_ta": "சாயல்குடிக் கடற்கரைப் பகுதியில் பனைத் தொழிலின் கூட்டு அமைப்புகள்: சாணார் (நாடார்) குலங்களின் பரம்பரைப் பனையேறும் சமூகங்கள், பெயரிடப்பட்ட பனைகளையோ தோப்புகளையோ குறிப்பிட்ட அறுவடை எல்லைகளுடன் குத்தகைக்கு எடுக்கும் வழக்கமான மர உரிமை முறை, மரங்கள், சாற்றுப் பங்குகள் குறித்த பிணக்குகளைத் தீர்க்கும் ஊர்ப் பனைப் பஞ்சாயத்துகள், சீவும் பருவத்தில் உழைப்பைப் பகிரும் பனையேறும் கூட்டுறவுகள், கருப்பட்டி, கள், பனை மரக்கட்டைகளைக் கடற்கரைத் துறைமுகங்களுக்குக் கொண்டு சென்ற வணிக வலைப்பின்னல்கள்.",
        "sources": [
            "Thurston, Castes and Tribes of Southern India (Shanan entry)",
            "Hardgrave, The Nadars of Tamilnad",
            "Tamil Nadu Palmyrah Workers Development Welfare Board Records"
        ],
        "content": "# Sayalgudi Traditional Toddy-Tappers Guilds & Palmyra Councils\n\nOn the Sayalgudi coast, a palmyra is never just a tree: it belongs to a family, a boundary and a council.\n\n### 1. Hereditary Tappers (*சாணார், நாடார்*)\n- Tapping has been the hereditary craft of the **Sanar (Nadar)** clans, father teaching son the climb and the knife.\n\n### 2. Tree Tenure (*மர உரிமை*)\n- By custom each family taps **named trees** or groves within fixed **harvesting boundaries**, often leased from landholders for a share of sap.\n\n### 3. Councils and Cooperatives (*பனைப் பஞ்சாயத்து*)\n- **Palmyra councils** settle disputes over trees and shares; **climbing cooperatives** pool labour in the tapping season.\n\n### 4. Trade (*வணிகம்*)\n- **Palm sugar, toddy and timber** went by cart and boat to the **coastal ports** of the Gulf of Mannar.\n"
    },
    {
        "slug": "place-sayalgudi-ancient-pandya-palmyra-haven",
        "file": "place-sayalgudi-ancient-pandya-palmyra-haven.md",
        "category": "place",
        "name_en": "Sayalgudi: Ancient Pandya Palmyra & Arid Littoral Haven",
        "name_ta": "சாயல்குடி - பண்டைய பாண்டியர் காலப் பனை வளம் மற்றும் பாலைக் கடற்கரைத் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "Sayalgudi (lat 9.1833, lng 78.4333), a coastal desert town in Ramanathapuram district fringing the Gulf of Mannar in the old Pandya country, celebrated for its dense ancient groves of millions of palmyra trees, its traditional spathe tapping, its manufacture of unrefined palm candy (panang kalkandu) and palm jaggery, and its maritime arid heritage of a palai shore.",
        "summary_ta": "சாயல்குடி (அட்சரேகை 9.1833, தீர்க்கரேகை 78.4333), பழைய பாண்டிய நாட்டில் மன்னார் வளைகுடாவை ஒட்டிய ராமநாதபுரம் மாவட்டத்தின் கடற்கரைப் பாலை நகரம்; லட்சக்கணக்கான பனைமரங்களின் அடர்ந்த பழமையான தோப்புகள், பாரம்பரியப் பாளை சீவுதல், சுத்திகரிக்காத பனங்கற்கண்டு, கருப்பட்டி உற்பத்தி, பாலைக் கடற்கரையின் கடல்சார் வறண்ட பாரம்பரியம் ஆகியவற்றுக்குப் புகழ்பெற்றது.",
        "sources": [
            "Ramanathapuram District Gazetteer",
            "Ramanathapuram District Statistical Handbook",
            "Oral Testimony of Sayalgudi Palm Candy Makers"
        ],
        "content": "# Sayalgudi: Ancient Pandya Palmyra & Arid Littoral Haven\n\n**Sayalgudi** (சாயல்குடி, `lat 9.1833, lng 78.4333`) is a coastal town of **Ramanathapuram district** on the **Gulf of Mannar**, in what was **Pandya** country.\n\n### 1. Coastal Desert\n- A flat, hot **palai** shore of sand and scrub, with little rain and brackish wells.\n\n### 2. Millions of Palmyras\n- Around the town stand **dense ancient groves** of palmyra, counted in the **millions** across the region, tapped daily for sap.\n\n### 3. Palm Candy\n- Sayalgudi is known for **unrefined palm candy** (*panang kalkandu*) crystallized from boiled pathani, and for palm jaggery.\n"
    },
    {
        "slug": "text-sangam-corpus-purananooru-and-malaipadukadam-on-foaming-kallu",
        "file": "text-sangam-corpus-purananooru-and-malaipadukadam-on-foaming-kallu.md",
        "category": "text",
        "name_en": "Sangam Corpus: Purananooru & Malaipadukadam on Foaming Kallu",
        "name_ta": "சங்க இலக்கியம் - புறநானூறு மற்றும் மலைபடுகடாத்தில் நுரைபொங்கும் கள் பதிவுகள்",
        "era": "Sangam Era",
        "year_start": -300,
        "year_end": 300,
        "thinai": "texts",
        "summary_en": "Sangam poetic passages on aromatic palm and honey wine: Purananooru verses, above all Avvaiyar's lament for Athiyaman (Puram 235), celebrating a chieftain who would share even a little toddy with his poet guests, and Malaipadukadam (Perunkousikanar's guide-poem to the hill chief Nannan) describing liquor matured in bamboo tubes, fragrant with honey and the sweet flowers of the mountains, offered to travelling musicians.",
        "summary_ta": "நறுமணக் கள், தேறல் குறித்த சங்கப் பாடல் பகுதிகள்: சிறிதளவு கள் கிடைத்தாலும் புலவர் விருந்தினருடன் பகிர்ந்துண்ட வள்ளலைப் போற்றும் புறநானூற்றுப் பாடல்கள், குறிப்பாக அதியமானுக்காக ஔவையார் பாடிய கையறுநிலைப் பாடல் (புறம் 235); மலை மன்னன் நன்னனிடம் ஆற்றுப்படுத்தும் பெருங்கௌசிகனாரின் மலைபடுகடாம், மூங்கில் குழாய்களில் முதிர்ந்த, தேனும் மலர்களும் மணக்கும் தேறலைக் கூத்தர்களுக்கு வழங்குவதை விவரிக்கிறது.",
        "sources": [
            "Purananooru (Avvaiyar, Puram 235)",
            "Malaipadukadam (Perunkousikanar)",
            "U. V. Swaminatha Iyer, Pathuppattu Critical Edition"
        ],
        "content": "# Sangam Corpus: Purananooru & Malaipadukadam on Foaming Kallu\n\nSangam poetry remembers toddy by its **smell, its froth and its sharing**.\n\n### 1. Purananooru (*புறநானூறு*)\n- In **Puram 235** Avvaiyar mourns **Athiyaman**: if he got a little toddy he gave it to her; if he got much, he drank happily while she sang. Sharing **even one bowl** with a guest was the mark of a great chief.\n\n### 2. Malaipadukadam (*மலைபடுகடாம்*)\n- The guide-poem to **Nannan's** hills describes liquor **matured in bamboo tubes**, fragrant with honey and **mountain flowers**, poured for the wandering musicians.\n"
    }
]

EDGES = [
    [
        "technology-palmyra-spathe-bruising-earthen-pot-hanging-and-lime-slaking",
        "uses_tool",
        "artifact-palmyra-leather-climbing-straps-bone-mallets-and-toddy-pots",
        "material_culture",
        "Sangam Era to Modern Era",
        "Tappers climb with thallu foot-loops, bruise the spathe with mallets and hang terracotta kalayam pots",
        "Ethnographic Record"
    ],
    [
        "technology-palmyra-spathe-bruising-earthen-pot-hanging-and-lime-slaking",
        "produces",
        "artifact-effervescent-fresh-kallu-toddy-and-calcium-stabilized-pathani",
        "material_culture",
        "Classical to Modern Era",
        "Limed pots yield sweet pathani while unlimed pots yield fresh kallu",
        "Field Survey"
    ],
    [
        "technology-palmyra-spathe-bruising-earthen-pot-hanging-and-lime-slaking",
        "supplies",
        "technology-wild-yeast-toddy-fermentation-and-distillation-dynamics",
        "material_culture",
        "Sangam Era to Modern Era",
        "Sap gathered in unlimed pots is the substrate for wild-yeast toddy fermentation",
        "Field Survey"
    ],
    [
        "technology-wild-yeast-toddy-fermentation-and-distillation-dynamics",
        "applies_concept",
        "concept-heterofermentative-ethanol-acetic-acid-microbiology-in-toddy",
        "material_culture",
        "Ancient to Modern Era",
        "Spontaneous toddy fermentation follows the yeast-then-acetic-bacteria succession",
        "Microbiological Analysis"
    ],
    [
        "technology-wild-yeast-toddy-fermentation-and-distillation-dynamics",
        "produces",
        "artifact-effervescent-fresh-kallu-toddy-and-calcium-stabilized-pathani",
        "material_culture",
        "Classical to Modern Era",
        "A few hours of sun-warmed fermentation turn the sap into frothy milky-white kallu",
        "Field Survey"
    ],
    [
        "concept-ramanathapuram-arid-littoral-palmyra-belt-and-groundwater-terroir",
        "supplies",
        "technology-palmyra-spathe-bruising-earthen-pot-hanging-and-lime-slaking",
        "material_culture",
        "Classical to Modern Era",
        "Deep-rooted palms on the saline aquifer belt yield high-Brix sap for tapping even in drought",
        "Hydrogeological Survey"
    ],
    [
        "institution-sayalgudi-traditional-toddy-tappers-guilds-and-palmyra-councils",
        "located_in",
        "place-sayalgudi-ancient-pandya-palmyra-haven",
        "material_culture",
        "Medieval to Modern Era",
        "Sanar tapper clans and palmyra councils work the groves around Sayalgudi",
        "Ethnographic Record"
    ],
    [
        "institution-sayalgudi-traditional-toddy-tappers-guilds-and-palmyra-councils",
        "uses_tool",
        "technology-palmyra-spathe-bruising-earthen-pot-hanging-and-lime-slaking",
        "material_culture",
        "Medieval to Modern Era",
        "Hereditary tappers practise and transmit spathe bruising and pot hanging",
        "Oral Testimony"
    ],
    [
        "place-sayalgudi-ancient-pandya-palmyra-haven",
        "applies_concept",
        "concept-ramanathapuram-arid-littoral-palmyra-belt-and-groundwater-terroir",
        "material_culture",
        "Classical to Modern Era",
        "Sayalgudi lies at the heart of the rainshadow littoral palmyra belt",
        "District Gazetteer"
    ],
    [
        "text-sangam-corpus-purananooru-and-malaipadukadam-on-foaming-kallu",
        "documents",
        "concept-sangam-toddy-drinking-rituals-heroic-feasting-and-warrior-hospitality",
        "material_culture",
        "Sangam Era",
        "Purananooru and Malaipadukadam record chiefs sharing scented wine with bards and warriors",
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
