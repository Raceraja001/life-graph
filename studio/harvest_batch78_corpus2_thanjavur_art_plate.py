#!/usr/bin/env python3
"""
Harvester: Batch 78 Corpus 2 - Ancient Tamil Thanjavur Repousse Metal Art Plate (Thanjavur Thattu)
Tri-Metal Sheet Layering, Brass-Silver Relief Chasing & Pitch-Bed Embossing.

Reads the 10 canonical dossiers already authored under moolam-chronicles/knowledge/,
upserts lore_nodes, inserts lore_edges, and embeds dual English + Tamil RAG chunks
(bge-m3, 1024-dim) into rag_chunks.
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
}


def category_dir(category: str) -> str:
    return CATEGORY_DIRS.get(category, category + "s")


DOSSIERS = [
    {
        "slug": "technology-tri-metal-sheet-layering-and-pitch-bed-tree-resin-backing",
        "category": "technology",
        "name_en": "Thanjavur Tri-Metal Sheet Layering & Pitch-Bed Tree-Resin Backing (Arakku-Padukai)",
        "name_ta": "தஞ்சாவூர் கலைத்தட்டின் மும்மாழை உலோகத் தகடு அடுக்குதல் மற்றும் அரக்குப் படுகை பின்தாங்கல் முறை",
        "era": "Thanjavur Maratha Period to Modern Era",
        "year_start": 1800,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Construction of the Thanjavur art plate from three metals: a heavy brass circular base plate (adi-thattu) blanked, rim-raised, laid out with dividers and grooved with a graver; a central copper medallion (naduvattam); and hand-embossed fine silver repousse foils; each relief worked on a melted arakku pitch bed of kungiliyam dammar or shellac tree resin, brick dust filler and castor oil plasticiser poured into a wooden tray on a rope ring, tuned with more brick dust in summer and more oil in winter, viscoelastic so it backs each blow yet slowly follows the relief; reliefs released, cleaned, trimmed with shears, backfilled with lac and cold-set by crimping their flanges into grooves of the brass base with no solder or glue, then polished with soap-nut and lacquered.",
        "summary_ta": "தஞ்சாவூர் கலைத்தட்டு மூன்று உலோகங்களால் ஆனது: கவராயத்தால் வரைந்து, விளிம்பு உயர்த்தி, உளியால் பள்ளம் வெட்டிய கனமான பித்தளை வட்ட அடித்தட்டு; நடுவில் செம்புப் பதக்கம்; கையால் புடைத்த மெல்லிய வெள்ளித் தகடுகள்; குங்கிலியம் அல்லது கொம்பரக்கு, செங்கல் தூள், ஆமணக்கு எண்ணெய் உருக்கிச் செய்த அரக்குப் படுகையில் ஒவ்வொரு உருவமும் புடைக்கப்படும்; கோடையில் கூடுதல் செங்கல் தூள், குளிரில் கூடுதல் எண்ணெய்; உருவங்களை வெட்டி, அரக்கால் நிரப்பி, பித்தளைத் தட்டின் பள்ளங்களில் விளிம்பை அழுத்தி மடக்கி, பற்றாசு இன்றிப் பொருத்தி, பூந்திக்கொட்டையால் மெருகேற்றுதல்.",
        "sources": [
            "GI Registry India, Thanjavur Art Plate specification",
            "Office of the Development Commissioner (Handicrafts), Thanjavur art plate documentation",
            "Untracht, Metal Techniques for Craftsmen (1968)"
        ],
        "file": "technology-tri-metal-sheet-layering-and-pitch-bed-tree-resin-backing.md",
    },
    {
        "slug": "technology-silver-sheet-repousse-punching-and-micro-chasing-embossing",
        "category": "technology",
        "name_en": "Thanjavur Silver-Sheet Repousse Punching & Micro-Chasing Embossing (Pori-Uli Velai)",
        "name_ta": "தஞ்சாவூர் வெள்ளித் தகட்டுப் புடைப்பு அடிப்பு மற்றும் நுண் செதுக்குப் புடைப்புச் சித்திர முறை",
        "era": "Thanjavur Maratha Period to Modern Era",
        "year_start": 1800,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The figure-making sequence of the Thanjavur art plate: design transfer following dhyana and tala proportions; outline tracing face-up with a kodu-uli tracer; flipping the annealed sheet face-down into pitch and bossing out head, limbs and prabhavali from the back with round urundai-uli punches in spirals from the centre over 3-6 rounds; filling the hollow back with pitch and turning face-up for front chasing - pushing down the ground with thattai-uli planishers, modelling, micro-chasing eyes with the kan-thirappu stroke, crowns, jewellery and garment borders with liners, and frosting the ground with pulli-uli matting punches; blowtorch annealing to dull red and quenching between rounds, tamarind pickling, burnishing high points; motifs of Ganesha, Lakshmi, Saraswati, Krishna, Nataraja and the Big Temple vimana.",
        "summary_ta": "தஞ்சைக் கலைத்தட்டின் உருவம் செய்யும் முறை: தியான சுலோகம், தாள அளவுப்படி வரைதல்; முகப்பில் கோடு உளியால் வெளிக்கோடு இடுதல்; பதனிட்ட தகட்டைக் கவிழ்த்து அரக்கில் வைத்து உருண்டை உளிகளால் பின்புறமிருந்து நடுவிலிருந்து சுருள் வட்டமாகப் பல சுற்றுகளில் புடைத்தல்; பின்புறக் குழியை அரக்கால் நிரப்பி, முகப்பைத் திருப்பி, தட்டை உளியால் பின்னணியை அழுத்தி, கண் திறப்பு, கிரீடம், அணிகலன், ஆடை விளிம்பு ஆகியவற்றை நுண்ணிய உளிகளால் செதுக்கி, புள்ளி உளியால் பின்னணிக்கு மென்மைத் தோற்றம் தருதல்; சுற்றுகளுக்கிடையே ஊதுவிளக்கால் மங்கிய சிவப்பு வரை சூடாக்கி நீரில் முக்குதல், புளித் தண்ணீரில் சுத்தம் செய்தல்.",
        "sources": [
            "GI Registry India, Thanjavur Art Plate method of production",
            "Untracht, Metal Techniques for Craftsmen (1968), repousse and chasing",
            "Crafts Council of India documentation of Thanjavur art plate workshops"
        ],
        "file": "technology-silver-sheet-repousse-punching-and-micro-chasing-embossing.md",
    },
    {
        "slug": "artifact-thanjavur-repousse-brass-silver-copper-art-plates-and-iconic-medallions",
        "category": "artifact",
        "name_en": "Thanjavur Repousse Brass-Silver-Copper Art Plates & Iconic Medallions",
        "name_ta": "தஞ்சாவூர் பித்தளை–வெள்ளி–செம்பு புடைப்புக் கலைத்தட்டுகளும் உருவப் பதக்கங்களும்",
        "era": "c. 1800 CE to Modern Era",
        "year_start": 1800,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The finished GI-certified Thanjavur art plate: a 10-60 cm brass base disc with raised rim and engraved creeper ground, a central copper or silver medallion of Ganesha, Lakshmi, Nataraja, Balaji or the Brihadeeswara vimana, rings of 4, 6 or 8 alternating silver and copper panels of Ashtalakshmi, Dashavatara, Navagraha or ashtamangala, annam and peacock borders, mounted on velvet in a glass-fronted wooden frame; typology of devotional, temple, iconic medallion, presentation and commemorative plates and thambalam trays; quality marks of relief height, kan-thirappu face work, detail density and an unbroken crimp line; use as the standard honour gift with a ponnadai shawl at weddings, housewarmings and felicitations; care against humidity and acid cleaners; sale through Poompuhar.",
        "summary_ta": "புவிசார் குறியீடு பெற்ற தஞ்சைக் கலைத்தட்டு: விளிம்பு உயர்த்தி கொடி வேலைப்பாடு செதுக்கிய 10–60 செ.மீ. பித்தளை அடித்தட்டு; நடுவில் விநாயகர், லட்சுமி, நடராஜர், பாலாஜி அல்லது பெரிய கோயில் விமானம் கொண்ட செம்பு அல்லது வெள்ளிப் பதக்கம்; அஷ்டலட்சுமி, தசாவதாரம், நவக்கிரகம் கொண்ட 4, 6, 8 வெள்ளி–செம்புச் சுற்றுப் பட்டங்கள்; அன்னம், மயில் விளிம்புகள்; வெல்வெட் பின்னணியுடன் கண்ணாடிச் சட்டத்தில் பொருத்துதல்; திருமணம், புதுமனை புகுவிழா, பாராட்டு விழாக்களில் பொன்னாடையுடன் வழங்கும் மரியாதைப் பரிசு; பூம்புகார் விற்பனை.",
        "sources": [
            "GI Registry India, Thanjavur Art Plate (2006-07 registration round)",
            "Poompuhar (TNHDC) catalogue descriptions",
            "Office of the Development Commissioner (Handicrafts), cluster profiles"
        ],
        "file": "artifact-thanjavur-repousse-brass-silver-copper-art-plates-and-iconic-medallions.md",
    },
    {
        "slug": "artifact-hardened-steel-chasing-punches-and-asphalt-pitch-lead-bossing-blocks",
        "category": "artifact",
        "name_en": "Hardened Steel Chasing Punches & Asphalt-Pitch and Lead Bossing Blocks of the Thanjavur Art-Plate Bench",
        "name_ta": "தஞ்சாவூர் கலைத்தட்டுப் பட்டறையின் கடினமாக்கிய எஃகு பொறி உளிகளும் அரக்கு–ஈயப் புடைப்புக் கட்டைகளும்",
        "era": "c. 1800 CE to Modern Era",
        "year_start": 1800,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The tool kit of the Thanjavur art-plate chaser: self-made pori-uli punches of high-carbon tool steel from old files and springs, filed and stoned to profile, hardened by quenching from cherry red and tempered to straw-yellow with a soft mushrooming head; families of kodu-uli tracers, urundai-uli doming punches, thattai-uli planishers, vadivu-uli modelling, pulli-uli matting, achchu-uli design stamps and muththu-uli beading punches; the springy-handled suththi chasing hammer; resin arakku and bitumen asphalt chaser's pitch trays on rope rings; eeya-kattai lead blocks for sinking and cutting with lead-poisoning caution; sandbags, end-grain wood blocks and steel stakes; kerosene and LPG blowtorches, charcoal braziers, gravers, shears, agate burnishers; inherited punch racks and Ayudha Puja.",
        "summary_ta": "தஞ்சைக் கலைத்தட்டுச் செதுக்குநரின் கருவிகள்: பழைய அரம், சுருள்வில் எஃகால் தாமே செய்த பொறி உளிகள், செம்மஞ்சள் வெப்பத்தில் நீரில் முக்கிக் கடினமாக்கி வைக்கோல் மஞ்சள் நிறத்தில் பதப்படுத்துதல்; கோடு உளி, உருண்டை உளி, தட்டை உளி, வடிவு உளி, புள்ளி உளி, அச்சு உளி, முத்து உளி; வளையும் கைப்பிடிச் சுத்தி; கயிற்று வளையத்தில் வைக்கும் மர அரக்குத் தட்டு, தார் அரக்கு; ஈயக் கட்டை, மணல் பை, மரக் கட்டை, எஃகு அடைகல்; மண்ணெண்ணெய், எரிவாயு ஊதுவிளக்கு, கரி அடுப்பு, கத்தரி, அகேட் மெருகுக் கருவி; பரம்பரை உளித் தொகுப்பு, ஆயுத பூஜை.",
        "sources": [
            "Untracht, Jewelry Concepts and Technology (1982), punch making and chaser's pitch",
            "Tool-steel hardening and tempering colour practice",
            "Occupational health literature on lead exposure in metal crafts"
        ],
        "file": "artifact-hardened-steel-chasing-punches-and-asphalt-pitch-lead-bossing-blocks.md",
    },
    {
        "slug": "concept-ductile-metal-plastic-deformation-work-hardening-and-annealing-metallurgy",
        "category": "concept",
        "name_en": "Ductile Metal Plastic Deformation, Work Hardening & Annealing Metallurgy of the Thanjavur Art Plate",
        "name_ta": "தஞ்சாவூர் கலைத்தட்டு உலோகங்களின் நெகிழ் உருமாற்றம், வேலைக் கடினமாதல் மற்றும் பதனிடும் வெப்பமூட்டல் உலோகவியல்",
        "era": "Modern Scientific Analysis",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Materials science of Thanjavur repousse: fine silver, copper and 70/30 alpha brass are ductile face-centred cubic metals with 12 {111}<110> slip systems that deform plastically by dislocation glide beyond yield; bossing is biaxial stretching that thins the dome, chasing compresses and gathers metal; work hardening raises dislocation density from 10^6-10^8 to 10^11-10^12 per cm2 following the Hollomon law, making the sheet ring, spring back and crack; low stacking-fault energy makes brass harden faster; annealing to dull red brings recovery and recrystallization of strain-free grains while overheating causes grain growth and orange-peel, sterling firescale and brass dezincification; stress-relief against season cracking; viscoelastic pitch relaxation tuned by brick dust and castor oil; galvanic series and silver sulphide tarnish.",
        "summary_ta": "தஞ்சைப் புடைப்புக் கலையின் பொருளியல் அறிவியல்: வெள்ளி, செம்பு, பித்தளை முகமைய கனசதுர நெகிழ் உலோகங்கள்; விளைவு வலிமையைத் தாண்டியதும் இடப்பெயர்ச்சிக் குறைபாடுகள் நழுவி நிலையான உருமாற்றம்; பின்புறப் புடைப்பு இருதிசை நீட்சியால் தகடு மெலியும்; ஓயாத அடியால் இடப்பெயர்ச்சி அடர்த்தி பெருகி வேலைக் கடினமாதல், ஒலி எழுப்புதல், விரிசல்; பித்தளை விரைவில் கடினமாகும்; மங்கிய சிவப்பு வரை சூடாக்கி மறுபடிகமாக்கல் மூலம் மென்மை மீட்பு, மிகைச் சூட்டில் மணி பெருக்கம், துத்தநாக இழப்பு; அரக்கின் பிசுபிசுப்பு–மீள்தன்மை; வெள்ளி சல்பைடு கருமை.",
        "sources": [
            "Callister, Materials Science and Engineering: An Introduction",
            "Dieter, Mechanical Metallurgy (Hollomon strain hardening)",
            "ASM Handbook Vols. 2 and 4, copper alloys and annealing"
        ],
        "file": "concept-ductile-metal-plastic-deformation-work-hardening-and-annealing-metallurgy.md",
    },
    {
        "slug": "concept-thanjavur-maratha-royal-court-patronage-and-cauvery-alluvial-metalcraft-terroir",
        "category": "concept",
        "name_en": "Thanjavur Maratha Royal Court Patronage & Cauvery Alluvial Metalcraft Terroir",
        "name_ta": "தஞ்சை மராட்டிய அரசவை ஆதரவும் காவிரி வண்டல் நிலத்தின் உலோகக் கலைச் சூழலும்",
        "era": "1674-1855 CE with Chola and Nayak Antecedents",
        "year_start": 1674,
        "year_end": 1855,
        "thinai": "Marutham",
        "summary_en": "Patronage ecology of the Thanjavur art plate: the succession of imperial Cholas, Thanjavur Nayaks and Bhonsle Marathas from Venkoji (Ekoji I) to Shivaji II; Serfoji II, adopted by Tulaja II, tutored by Schwartz, installed in 1798 and left by the 1799 treaty with only the fort, palace and revenues, turning to Saraswathi Mahal, a Devanagari press, Dhanvantari Mahal and palace karkhanas; the Cauvery delta's Kallanai-irrigated alluvial paddy surplus feeding devadana temples, brahmadeyas and the treasury; temple demand for kavacham, vahanas and plates; an ore-less terroir of imported Deccan and Khetri copper, Zawar zinc and melted coin silver via Kumbakonam, Nagapattinam and Tranquebar; the Swamimalai, Nachiarkoil and Kumbakonam metal cluster; post-1855 shift to markets, state patronage and GI.",
        "summary_ta": "தஞ்சைக் கலைத்தட்டை வளர்த்த ஆதரவுச் சூழல்: சோழர், தஞ்சை நாயக்கர், வெங்கோஜி முதல் இரண்டாம் சிவாஜி வரையிலான போன்ஸ்லே மராட்டியர்; துளஜாவால் தத்தெடுக்கப்பட்டு சுவார்ட்ஸிடம் கல்வி கற்று 1798இல் அரியணை ஏறி 1799 உடன்படிக்கையால் கோட்டை, அரண்மனை மட்டும் கொண்ட இரண்டாம் சரபோஜி சரஸ்வதி மகால், அச்சகம், தன்வந்திரி மகால், அரண்மனைக் கார்க்கானாக்களுக்குச் செல்வம் செலவிட்டது; கல்லணை பாசனக் காவிரி வண்டல் நெல் உபரி கோயில், பிரமதேயம், அரச கருவூலத்துக்குச் சென்றது; தாது இல்லாத நிலம், இறக்குமதிச் செம்பு, துத்தநாகம், நாணய வெள்ளி; சுவாமிமலை, நாச்சியார்கோவில், கும்பகோணம் உலோகக் கலைக் கொத்து.",
        "sources": [
            "Subramanian, The Maratha Rajas of Tanjore (1928)",
            "Hickey, The Tanjore Mahratta Principality in Southern India (1873)",
            "Thanjavur District Gazetteer (Hemingway, 1906)"
        ],
        "file": "concept-thanjavur-maratha-royal-court-patronage-and-cauvery-alluvial-metalcraft-terroir.md",
    },
    {
        "slug": "concept-kammalar-viswakarma-metal-artisan-guilds-and-raja-serfoji-court-lore",
        "category": "concept",
        "name_en": "Kammalar-Viswakarma Metal Artisan Guilds & Raja Serfoji Court Lore",
        "name_ta": "கம்மாளர்–விஸ்வகர்ம உலோகக் கைவினைஞர் குழுமங்களும் இராஜா சரபோஜி அரசவை மரபுக் கதைகளும்",
        "era": "Chola Period to Modern Era",
        "year_start": 850,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The artisan world of the Thanjavur art plate: the Kammalar aindhozhil five crafts of Kollar ironsmiths forging punches, Thachar carpenters making frames and pitch trays, Kannar braziers raising brass bases, Thattar goldsmiths chasing silver, and Kal-thachar stone carvers sharing the shilpa canon; Viswakarma descent from Manu, Maya, Tvashta, Silpi and Daivajna, the poonool and Achari title, left-hand caste disputes; tala proportions and dhyana-slokas; aasaan-led pattarai apprenticeship; Viswakarma Jayanti, Ayudha Puja and the kan-thirappu eye-opening; Chola temple thattan and kannan artisans with jeevitham land and kammala-sabha assemblies; Raja Serfoji court lore of the founding commission, reworked temple metal, the Thanjavur painting twin and European gifts, with the historian's caution that no dated founding record is known.",
        "summary_ta": "தஞ்சைக் கலைத்தட்டின் கைவினைஞர் உலகம்: உளி செய்யும் கொல்லர், சட்டம் செய்யும் தச்சர், பித்தளைத் தட்டு செய்யும் கன்னார், வெள்ளி புடைக்கும் தட்டார், சிற்ப நூல் அளவைப் பகிரும் கல்தச்சர் என்ற கம்மாளர் ஐந்தொழில்; மனு, மயன், துவஷ்டா, சில்பி, தெய்வஞ்ஞர் என்ற விஸ்வகர்மாவின் ஐந்து மைந்தர்; பூணூல், ஆசாரி பட்டம், இடங்கை வலங்கைச் சச்சரவு; தாள அளவு, தியான சுலோகம்; ஆசான் தலைமையிலான பட்டறைப் பயிற்சி; விஸ்வகர்ம ஜெயந்தி, ஆயுத பூஜை, கண் திறப்பு; சரபோஜி மன்னர் கலைத்தட்டைத் தோற்றுவித்த மரபுக் கதைகள்.",
        "sources": [
            "Thurston, Castes and Tribes of Southern India (1909), Kammalan",
            "Brimnes, Constructing the Colonial Encounter: Right and Left Hand Castes (1999)",
            "South Indian Inscriptions Vol. II, Thanjavur inscriptions of Rajaraja I"
        ],
        "file": "concept-kammalar-viswakarma-metal-artisan-guilds-and-raja-serfoji-court-lore.md",
    },
    {
        "slug": "institution-thanjavur-traditional-art-plate-makers-guilds-and-handicraft-societies",
        "category": "institution",
        "name_en": "Thanjavur Traditional Art-Plate Makers' Guilds & Handicraft Societies",
        "name_ta": "தஞ்சாவூர் பாரம்பரிய கலைத்தட்டு செய்வோர் குழுமங்களும் கைவினைச் சங்கங்களும்",
        "era": "19th Century to Modern Era",
        "year_start": 1855,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Institutions of the Thanjavur art-plate craft: hereditary pattarai family workshops with base makers, chasers, setters and women finishers on piece-rate kooli, merchants advancing silver weighed back against agreed wastage, 8-10 year apprenticeships; post-independence Tamil Nadu industrial handicraft cooperative societies pooling sheet and bank-financed silver; Poompuhar (Tamil Nadu Handicrafts Development Corporation, 1973), the Development Commissioner (Handicrafts), District Industries Centre and official government gift orders; GI registration under the Geographical Indications of Goods Act 1999 in the 2006-07 round recording tri-metal construction, pitch-bed repousse and solderless setting, with authorised users in the GI Journal; market channels near the Big Temple, crafts fairs and diaspora exports; pressures of silver price, machine stamping, youth exit and lead exposure.",
        "summary_ta": "தஞ்சைக் கலைத்தட்டுக் கைவினை அமைப்புகள்: அடித்தட்டு செய்வோர், புடைப்போர், பொருத்துவோர், மெருகேற்றும் பெண்கள் கொண்ட பரம்பரைப் பட்டறைகள், துண்டுக் கூலி, வணிகர் வெள்ளி முன்பணம், 8–10 ஆண்டுப் பயிற்சி; சுதந்திரத்துக்குப் பின் கைவினைக் கூட்டுறவுச் சங்கங்கள்; பூம்புகார் (தமிழ்நாடு கைவினைப் பொருட்கள் வளர்ச்சிக் கழகம், 1973), கைவினை வளர்ச்சி ஆணையர் அலுவலகம், மாவட்டத் தொழில் மையம், அரசு அன்பளிப்பு ஆணைகள்; 1999 புவிசார் குறியீட்டுச் சட்டப்படி 2006–07இல் பதிவு; பெரிய கோயில் அருகே விற்பனை; வெள்ளி விலை, இயந்திர அச்சுப் போலிகள், இளைஞர் வெளியேற்றம், ஈய ஆபத்து.",
        "sources": [
            "GI Registry Chennai, GI Journal entries for Thanjavur Art Plate",
            "Poompuhar (TNHDC) institutional information",
            "Office of the Development Commissioner (Handicrafts), cluster reports"
        ],
        "file": "institution-thanjavur-traditional-art-plate-makers-guilds-and-handicraft-societies.md",
    },
    {
        "slug": "place-thanjavur-ancient-cholanadu-art-plate-haven",
        "category": "place",
        "name_en": "Thanjavur: Ancient Cholanadu Art-Plate Haven of the Cauvery Delta",
        "name_ta": "தஞ்சாவூர்: காவிரிப் படுகையின் பண்டைய சோழநாட்டுக் கலைத்தட்டுத் தலம்",
        "era": "Chola Capital (9th Century CE) to Modern Era",
        "year_start": 850,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Thanjavur (Tanjore), lat 10.78 lng 79.13, Thanjavur District, on the Vadavaru in the heart of the Cauvery delta, Marutham farmland about 59 m above sea level with northeast-monsoon humidity; Chola capital from Vijayalaya c. 850, seat of Rajaraja I's Brihadeeswara (Rajarajeswaram) of c. 1010, UNESCO Great Living Chola Temples 1987, then Nayak and Bhonsle Maratha capital until British annexation in 1855; home of the GI Thanjavur Art Plate alongside Thanjavur paintings, veena and thalaiyatti bommai dolls; art-plate workshops in Kammalar homes near the Maratha palace and Big Temple, sales near the temple, Poompuhar and the palace with Saraswathi Mahal Library and Modi records; neighbouring Swamimalai, Nachiarkoil and Kumbakonam metal villages.",
        "summary_ta": "தஞ்சாவூர், அகலாங்கு 10.78, நெட்டாங்கு 79.13, தஞ்சாவூர் மாவட்டம், காவிரிப் படுகையின் நடுவில் வடவாற்றங்கரையில் மருத நிலம்; கி.பி. 850இல் விஜயாலய சோழன் முதல் சோழர் தலைநகர், இராஜராஜனின் பெரிய கோயில் (இராஜராஜேஸ்வரம்), 1987 யுனெஸ்கோ உலகப் பாரம்பரியச் சின்னம், பின் நாயக்கர், மராட்டியர் தலைநகர், 1855இல் ஆங்கிலேயர் இணைப்பு; தஞ்சை ஓவியம், வீணை, தலையாட்டி பொம்மையுடன் புவிசார் குறியீடு பெற்ற தஞ்சைக் கலைத்தட்டின் தாயகம்; அரண்மனை, பெரிய கோயில் அருகே கம்மாளர் வீடுகளில் பட்டறைகள்; சரஸ்வதி மகால் நூலகம், மோடி ஆவணங்கள்; அருகே சுவாமிமலை, நாச்சியார்கோவில், கும்பகோணம்.",
        "sources": [
            "UNESCO World Heritage List, Great Living Chola Temples",
            "Thanjavur District Gazetteer",
            "GI Registry India, Thanjavur Art Plate"
        ],
        "file": "place-thanjavur-ancient-cholanadu-art-plate-haven.md",
    },
    {
        "slug": "text-maratha-modi-records-and-thanjavur-palace-epigraphs-on-metal-chasing-royal-gifts",
        "category": "text",
        "name_en": "Maratha Modi Records & Thanjavur Palace Epigraphs on Metal Chasing and Royal Gifts",
        "name_ta": "மராட்டிய மோடி ஆவணங்களும் தஞ்சை அரண்மனைக் கல்வெட்டுகளும்: உலோகச் செதுக்கு வேலை மற்றும் அரச அன்பளிப்புகள்",
        "era": "1674-1855 CE with 11th Century Chola Background",
        "year_start": 1010,
        "year_end": 1855,
        "thinai": "Marutham",
        "summary_en": "Documentary sources for Thanjavur court metalcraft: the Modi cursive-script Marathi administrative records of the Bhonsle court in the Saraswathi Mahal Library, translated into Tamil by Tamil University Thanjavur under K. M. Venkataramaiah, with karkhana accounts of goldsmith and brazier wages, purchase registers of silver, copper and brass sheet, temple orders for kavacham and vahanas, gift registers to dignitaries and British officials, festival accounts and artisan petitions; the 11th-century Rajarajeswaram Chola inscriptions in South Indian Inscriptions Vol. II weighing gold and silver donations in kalanju and manjadi and naming thattan and kannan artisans; Serfoji II's c. 1803 Marathi Bhonsle Vamsa Charitra dynasty inscription on the Brihadeeswara walls; Sarabhendra literature, Schwartz and Heber accounts; no dated art-plate founding record yet identified.",
        "summary_ta": "தஞ்சை அரசவை உலோகக் கலைக்கான ஆவணச் சான்றுகள்: சரஸ்வதி மகால் நூலகத்தில் உள்ள போன்ஸ்லே அரசவையின் மோடி எழுத்து மராத்தி நிர்வாக ஆவணங்கள், தமிழ்ப் பல்கலைக்கழகம் வெளியிட்ட தமிழ் மொழிபெயர்ப்புகள்; கார்க்கானா கூலிக் கணக்குகள், வெள்ளி, செம்பு, பித்தளை வாங்கிய பதிவுகள், கோயில் கவசம், வாகன ஆணைகள், அன்பளிப்புப் பதிவேடுகள், கைவினைஞர் மனுக்கள்; கழஞ்சு, மஞ்சாடி எடையில் பொன், வெள்ளிக் கொடைகளைப் பதிந்த இராஜராஜேஸ்வரச் சோழர் கல்வெட்டுகள்; பெரிய கோயில் சுவரில் இரண்டாம் சரபோஜியின் போன்ஸ்லே வம்ச சரித்திர மராத்திக் கல்வெட்டு.",
        "sources": [
            "Venkataramaiah (ed.), Tamil University publications of Thanjavur Maratha Modi documents",
            "South Indian Inscriptions Vol. II (Hultzsch), Thanjavur inscriptions",
            "Saraswathi Mahal Library catalogue of Modi records"
        ],
        "file": "text-maratha-modi-records-and-thanjavur-palace-epigraphs-on-metal-chasing-royal-gifts.md",
    },
]

T1 = "technology-tri-metal-sheet-layering-and-pitch-bed-tree-resin-backing"
T2 = "technology-silver-sheet-repousse-punching-and-micro-chasing-embossing"
A1 = "artifact-thanjavur-repousse-brass-silver-copper-art-plates-and-iconic-medallions"
A2 = "artifact-hardened-steel-chasing-punches-and-asphalt-pitch-lead-bossing-blocks"
C1 = "concept-ductile-metal-plastic-deformation-work-hardening-and-annealing-metallurgy"
C2 = "concept-thanjavur-maratha-royal-court-patronage-and-cauvery-alluvial-metalcraft-terroir"
C3 = "concept-kammalar-viswakarma-metal-artisan-guilds-and-raja-serfoji-court-lore"
I1 = "institution-thanjavur-traditional-art-plate-makers-guilds-and-handicraft-societies"
P1 = "place-thanjavur-ancient-cholanadu-art-plate-haven"
X1 = "text-maratha-modi-records-and-thanjavur-palace-epigraphs-on-metal-chasing-royal-gifts"

# (source, relation, target, layer, era, description, evidence)
EDGES = [
    (T1, "precedes", T2, "material_culture", "c. 1800 to Modern Era",
     "Annealed sheet is bedded in arakku pitch before back-bossing and front chasing", "GI Specification"),
    (T2, "precedes", T1, "material_culture", "c. 1800 to Modern Era",
     "Finished reliefs return to the layering stage for trimming, backfilling and crimp-setting into the brass base", "GI Specification"),
    (T1, "uses", A2, "material_culture", "c. 1800 to Modern Era",
     "Resin and asphalt pitch trays, gravers and shears prepare and set the tri-metal layers", "Craft Documentation"),
    (T2, "uses", A2, "material_culture", "c. 1800 to Modern Era",
     "Tracers, doming, planishing and matting pori-uli punches and the chasing hammer raise the relief", "Craft Documentation"),
    (T1, "produces", A1, "material_culture", "c. 1800 to Modern Era",
     "Brass base, copper medallion and silver foils are cold-set into the finished art plate", "GI Specification"),
    (T2, "produces", A1, "material_culture", "c. 1800 to Modern Era",
     "Micro-chased deity, temple and floral reliefs form the plate's iconic medallions", "Field Documentation"),
    (C1, "explains", T2, "knowledge", "Modern Era",
     "Work hardening and recrystallization explain the chase-anneal-chase cycle", "Metallurgy Literature"),
    (C1, "explains", T1, "knowledge", "Modern Era",
     "Viscoelastic pitch relaxation explains the brick-dust and castor-oil tuning of the bed", "Rheology Literature"),
    (C1, "explains", A2, "knowledge", "Modern Era",
     "Martensitic hardening and tempering explain why punch faces hold their profile", "Metallurgy Literature"),
    (C2, "contextualizes", A1, "history", "1674-1855",
     "Serfoji II's court gift culture frames the origin tradition of the art plate", "Historical Analysis"),
    (C2, "shapes", I1, "economy", "1674-1855",
     "Palace karkhanas and temple demand preceded cooperatives and state handicraft bodies", "Historical Analysis"),
    (C2, "located_in", P1, "geography", "1674-1855",
     "Maratha patronage and the Cauvery delta surplus centred on Thanjavur", "District Gazetteer"),
    (C3, "practices", T2, "social", "Chola Period to Modern Era",
     "Thattar goldsmiths chase silver while Kollar ironsmiths forge punches and Kannar raise brass bases", "Ethnography"),
    (C3, "contextualizes", I1, "social", "Chola Period to Modern Era",
     "Hereditary Kammalar pattarai lineages underlie the modern societies", "Ethnography"),
    (C3, "associated_with", C2, "history", "1798-1832",
     "Serfoji court lore links the Kammalar workshops to Maratha royal patronage", "Oral Tradition"),
    (I1, "located_in", P1, "geography", "19th Century to Modern Era",
     "Workshops, cooperatives and Poompuhar outlets operate in and around Thanjavur", "Handicrafts Documentation"),
    (I1, "trades", A1, "economy", "19th Century to Modern Era",
     "GI-authorised producers sell plates through Poompuhar, temple-side shops and gift orders", "GI Journal"),
    (T1, "located_in", P1, "geography", "c. 1800 to Modern Era",
     "The tri-metal layering method is defined for the Thanjavur GI area", "GI Specification"),
    (A1, "located_in", P1, "geography", "c. 1800 to Modern Era",
     "Thanjavur Art Plate is a Geographical Indication of Thanjavur", "GI Registry"),
    (X1, "documents", C2, "literary", "1674-1855",
     "Modi karkhana accounts and gift registers record Maratha court metalwork patronage", "Archival Analysis"),
    (X1, "documents", C3, "literary", "1010-1855",
     "Chola inscriptions and Modi petitions name thattan and kannan artisans", "Epigraphic Analysis"),
    (X1, "associated_with", P1, "literary", "1010-1855",
     "Rajarajeswaram inscriptions and Saraswathi Mahal Modi bundles are held at Thanjavur", "Archival Record"),
    (P1, "associated_with", "place-thanjavur", "geography", "Chola Period to Modern Era",
     "Same city: art-plate craft node complements the general Thanjavur node", "District Gazetteer"),
    (P1, "associated_with", "place-thanjavur-ancient-chola-saraswathi-mahal-manuscript-haven", "geography", "Chola Period to Modern Era",
     "The Saraswathi Mahal manuscript haven holds the Modi records of the art-plate court", "Archival Record"),
    (T2, "associated_with", "concept-royal-filigree-wire-drawing-and-repousse-leafwork", "material_culture", "Medieval to Modern Era",
     "Shared repousse sheet-metal techniques of Tamil precious-metal work", "Craft Comparison"),
]


def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text}, timeout=120)
    resp.raise_for_status()
    emb = resp.json()["embedding"]
    if len(emb) != 1024:
        raise ValueError(f"Expected 1024-dim embedding, got {len(emb)}")
    return emb


def load_content(d: dict) -> str:
    path = os.path.join(DOSSIER_DIR, category_dir(d["category"]), d["file"])
    with open(path, encoding="utf-8") as f:
        return f.read()


def main():
    print("=== Phase 1: Load Markdown Dossiers ===")
    for d in DOSSIERS:
        d["content"] = load_content(d)
        print(f"Loaded dossier: {d['file']} ({len(d['content'])} chars)")

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    print("=== Phase 2: Lore Nodes Upsert ===")
    for d in DOSSIERS:
        props = {"category": d["category"], "canonical_file": d["file"],
                 "batch": 78, "corpus": 2}
        if d["category"] == "place":
            props.update({"lat": 10.7800, "lng": 79.1300,
                          "region": "Marutham, Cauvery Delta, Thanjavur District"})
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
            d["summary_ta"], d["sources"], "material_culture", json.dumps(props)
        ))
        print(f"Upserted node: {d['slug']}")
    conn.commit()

    print("=== Phase 3: Lore Edges Insert ===")
    for src, rel, tgt, layer, era, desc, ev in EDGES:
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
        slug = d["slug"]
        source_ref = d["sources"][0] if d["sources"] else "Oral Tradition"
        cur.execute("DELETE FROM rag_chunks WHERE node_slug = %s", (slug,))

        text_en = d["summary_en"] + " " + d["content"][:800]
        cur.execute("""
            INSERT INTO rag_chunks (node_slug, shelf, language, title, content, source_ref, embedding)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (slug, d["category"], "en", d["name_en"] + " (Overview)", text_en, source_ref, get_embedding(text_en)))

        text_ta = d["summary_ta"] + " " + d["name_ta"]
        cur.execute("""
            INSERT INTO rag_chunks (node_slug, shelf, language, title, content, source_ref, embedding)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (slug, d["category"], "ta", d["name_ta"] + " (கண்ணோட்டம்)", text_ta, source_ref, get_embedding(text_ta)))
        print(f"Embedded 2 chunks for: {slug}")
    conn.commit()

    cur.close()
    conn.close()
    print(f"=== Harvester Complete: {len(DOSSIERS)} nodes, {len(EDGES)} edges, {2 * len(DOSSIERS)} chunks ===")


if __name__ == "__main__":
    main()
