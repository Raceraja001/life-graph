#!/usr/bin/env python3
"""
Harvester: Batch 60 - Ancient Coromandel Kalamkari, Wax-Resist Chintz & Natural Mordant Dyeing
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
    "slug": "technology-kalamkari-iron-acetate-black-mordant-fermentation-and-alum-red-painting",
    "file": "technology-kalamkari-iron-acetate-black-mordant-fermentation-and-alum-red-painting.md",
    "category": "technology",
    "name_en": "Kalamkari Iron Acetate Black Mordant Fermentation & Alum Red Painting",
    "name_ta": "கலம்காரி இரும்பு அசிட்டேட் கருப்புச் சாய நொதித்தல் மற்றும் படிகாரச் சிவப்பு வரைதல்",
    "era": "Sangam Era to Late Medieval Era",
    "year_start": -300,
    "year_end": 1800,
    "thinai": "marutham",
    "summary_en": "The two-mordant kalamkari painting sequence: rusted scrap iron, horseshoes and nails are steeped for 15-20 days in jaggery water with palm toddy or rice gruel so that acetic fermentation dissolves the rust into kasim (iron acetate liquor), which the painter draws with a bamboo kalam on myrobalan-primed cloth to give instant ferric-tannate karuppu black outlines; a second kalam then paints alum (padikaram) solution thickened with gum into the areas meant to be red, the cloth is boiled in a copper vessel with powdered chayroot (Oldenlandia umbellata, saya-ver) or Indian madder (Rubia cordifolia, manjitti) so red develops only where alum lies, and unmordanted ground is cleared by washing and cowdung-and-sun bleaching.",
    "summary_ta": "இரண்டு சாயநிலைப்பி கலம்காரி வரைமுறை: துருப்பிடித்த பழைய இரும்பு, குதிரைலாடம், ஆணிகளை வெல்லநீர், பனங்கள் அல்லது கஞ்சியில் 15-20 நாள் ஊறவைத்து நொதிக்கவிட்டு 'கசிம்' எனும் இரும்பு அசிட்டேட் கரைசல் தயாரித்து, கடுக்காய் பூசிய துணியில் மூங்கில் கலத்தால் வரைந்து உடனே 'கருப்பு' கோடுகள் பெறுதல்; பின் பசை கலந்த படிகாரக் கரைசலைச் சிவப்பு வேண்டிய இடங்களில் வரைந்து, சாயவேர் (இம்பூறல்) அல்லது மஞ்சிட்டியுடன் செப்புப் பாத்திரத்தில் கொதிக்கவைத்து படிகாரம் உள்ள இடத்தில் மட்டும் சிவப்பு தோன்றச் செய்து, சாணம்-வெயில் வெளுப்பால் பின்புலத்தைத் தூய்மையாக்குதல்.",
    "sources": [
      "Irwin, J. & Hall, M., Indian Painted and Printed Fabrics (Calico Museum, 1971)",
      "Beaulieu, A. de, Manuscript on the Manufacture of Pondicherry Chintz (c. 1734), Muséum national d'Histoire naturelle, Paris",
      "Coeurdoux, G.-L., Lettres édifiantes et curieuses (Pondicherry chintz letters, 1742-1748)",
      "Varadarajan, L., South Indian Traditions of Kalamkari (1982)",
      "Cardon, D., Natural Dyes: Sources, Tradition, Technology and Science (2007)"
    ],
    "content": "---\nslug: technology-kalamkari-iron-acetate-black-mordant-fermentation-and-alum-red-painting\ncategory: technology\nname_en: Kalamkari Iron Acetate Black Mordant Fermentation & Alum Red Painting\nname_ta: கலம்காரி இரும்பு அசிட்டேட் கருப்புச் சாய நொதித்தல் மற்றும் படிகாரச் சிவப்பு வரைதல்\nera: Sangam Era to Late Medieval Era\nyear_start: -300\nyear_end: 1800\nthinai: marutham\nsummary_en: The two-mordant kalamkari painting sequence: rusted scrap iron, horseshoes and nails are steeped for 15-20 days in jaggery water with palm toddy or rice gruel so that acetic fermentation dissolves the rust into kasim (iron acetate liquor), which the painter draws with a bamboo kalam on myrobalan-primed cloth to give instant ferric-tannate karuppu black outlines; a second kalam then paints alum (padikaram) solution thickened with gum into the areas meant to be red, the cloth is boiled in a copper vessel with powdered chayroot (Oldenlandia umbellata, saya-ver) or Indian madder (Rubia cordifolia, manjitti) so red develops only where alum lies, and unmordanted ground is cleared by washing and cowdung-and-sun bleaching.\nsummary_ta: இரண்டு சாயநிலைப்பி கலம்காரி வரைமுறை: துருப்பிடித்த பழைய இரும்பு, குதிரைலாடம், ஆணிகளை வெல்லநீர், பனங்கள் அல்லது கஞ்சியில் 15-20 நாள் ஊறவைத்து நொதிக்கவிட்டு 'கசிம்' எனும் இரும்பு அசிட்டேட் கரைசல் தயாரித்து, கடுக்காய் பூசிய துணியில் மூங்கில் கலத்தால் வரைந்து உடனே 'கருப்பு' கோடுகள் பெறுதல்; பின் பசை கலந்த படிகாரக் கரைசலைச் சிவப்பு வேண்டிய இடங்களில் வரைந்து, சாயவேர் (இம்பூறல்) அல்லது மஞ்சிட்டியுடன் செப்புப் பாத்திரத்தில் கொதிக்கவைத்து படிகாரம் உள்ள இடத்தில் மட்டும் சிவப்பு தோன்றச் செய்து, சாணம்-வெயில் வெளுப்பால் பின்புலத்தைத் தூய்மையாக்குதல்.\nsources:\n  - Irwin, J. & Hall, M., Indian Painted and Printed Fabrics (Calico Museum, 1971)\n  - Beaulieu, A. de, Manuscript on the Manufacture of Pondicherry Chintz (c. 1734), Muséum national d'Histoire naturelle, Paris\n  - Coeurdoux, G.-L., Lettres édifiantes et curieuses (Pondicherry chintz letters, 1742-1748)\n  - Varadarajan, L., South Indian Traditions of Kalamkari (1982)\n  - Cardon, D., Natural Dyes: Sources, Tradition, Technology and Science (2007)\n---\n\n# Kalamkari Iron Acetate Black Mordant Fermentation & Alum Red Painting\n\n**Kalamkari** (from Persian *qalam*, pen, and *kari*, work) is the hand-painted and mordant-dyed cotton of the Coromandel coast. In Tamil it belongs to the older family of *eḻuttu-p-puṭavai*, \"written/painted cloth\". The black outline and the red ground are made by two separate **mordant** chemistries laid on with the pen *before* any dye bath. The painter never paints colour directly. He paints metal salts, and the dye bath reveals them.\n\n### 1. Kasim: Fermenting the Iron Black\n1. **Charge:** rusted scrap iron (old nails, broken sickles, horseshoes) is packed into a large earthen pot (*thazhi*).\n2. **Liquor:** water sweetened with **jaggery** (*vellam*, about 1 kg per 10 L), often with palm toddy (*kal*) or sour rice gruel (*kanji*) as a starter.\n3. **Fermentation (15–20 days):** wild yeasts turn sugar to ethanol, and *Acetobacter* then oxidises it to acetic acid. The acid dissolves iron oxide-hydroxide (FeOOH): Fe₂O₃·nH₂O + 6 CH₃COOH → 2 Fe(CH₃COO)₃ + (3+n) H₂O. Metallic iron also reduces part of it to **ferrous acetate**. The liquor turns brown-black with a sour smell and is called *kasim* (Telugu *kasimi*, Tamil *karuppu-neer*).\n4. **Thickening:** a little gum (*vel-velam* / acacia gum) or more jaggery is added so the liquor does not run on the cloth.\n\n### 2. Drawing the Karuppu Outline\n- The cloth has already been primed with **kadukkai** (myrobalan) tannin in buffalo milk (see the myrobalan concept dossier). When the iron liquor touches tannin, **ferric tannate** forms at once: a blue-black insoluble complex. The line appears black the moment it is drawn.\n- The painter uses a **bamboo kalam** with a wool or hair reservoir (see the artifact dossier). Capillary flow from the reservoir gives an even line 0.5–1.5 mm wide.\n- Too much acid or old kasim \"burns\" the cotton over decades. This is why black outlines on old chintz are often the first part to crumble.\n\n### 3. Alum Painting for Red\n- **Alum** (*padikaram*, potassium aluminium sulphate, KAl(SO₄)₂·12H₂O) is dissolved in water at about 5–10 %, thickened with gum, and sometimes tinted with sappanwood so the painter can see where he has painted.\n- It is drawn into every area meant to be red, pink or (with iron) purple-brown. Diluted alum gives pink. Alum mixed with a little kasim gives maroon and violet-brown.\n- The alum is allowed to dry and \"age\" a day or more. The cloth is then washed in running water to remove unfixed salt and gum.\n\n### 4. The Chayroot Boil\n- **Chayroot** (*Oldenlandia umbellata*, Tamil *sayaver* / *imbūral*) grows on sandy coastal soils of the Coromandel. Its root bark is rich in **alizarin** and related anthraquinones. **Indian madder** (*Rubia cordifolia*, *manjitti*) and *Morinda* root (*nuna*) were also used.\n- The cloth goes into a **copper or brass vat** with crushed root and water, often with a little lime or chalky well water. It is heated slowly to just under boiling for several hours.\n- Alizarin binds as a red **aluminium lake** where alum lies, as a dark brown-black with iron, and does not bind on bare cotton. Only the painted areas take colour (chemistry in the alizarin concept dossier).\n- Coromandel well water rich in calcium was praised by European observers. Calcium is now known to be part of the Al–Ca–alizarin lake.\n\n### 5. Clearing the Ground\n- After the boil, the unmordanted ground has a dull pink stain. It is cleared by washing, steeping in **cowdung and water**, and spreading on the riverbank sand to **sun-bleach**, sprinkled with water several times a day.\n- Yellow and green come later: yellow from myrobalan flowers or pomegranate rind painted on, and green from yellow painted over indigo blue.\n"
  },
  {
    "slug": "technology-wax-and-clay-resist-indigo-vat-immersion-and-riverbank-bleaching-technology",
    "file": "technology-wax-and-clay-resist-indigo-vat-immersion-and-riverbank-bleaching-technology.md",
    "category": "technology",
    "name_en": "Wax & Clay Resist, Indigo Vat Immersion & Riverbank Bleaching Technology",
    "name_ta": "மெழுகு மற்றும் களிமண் தடுப்பு, அவுரி நீலத் தொட்டி அமிழ்த்தல் மற்றும் ஆற்றங்கரை வெளுப்புத் தொழில்நுட்பம்",
    "era": "Early Medieval Era to Late Medieval Era",
    "year_start": 600,
    "year_end": 1850,
    "thinai": "marutham",
    "summary_en": "How Coromandel chintz makers got blue: every area that must not turn blue (white ground, red and black zones) is covered with a hot resist of beeswax (thaen-mezhugu) melted with dammar resin (kungiliyam) at roughly 4:1, applied with a metal-tipped kalam or a cloth brush, sometimes backed with a clay-and-gum paste on large areas; the waxed cloth is dipped cold, many times over, in a fermented indigo vat (avuri / neeli) where leuco-indigo is held reduced by lime and jaggery, each dip followed by airing so it reoxidises to blue; the wax is then boiled off in a large pot, skimmed for reuse, and the cloth is laid wet on riverbank sand beside the Kaveri and Vettar for repeated sun-and-dung bleaching.",
    "summary_ta": "சோழமண்டலச் சித்திரத் துணியில் நீலம் பெறும் முறை: நீலம் ஆகக்கூடாத வெண்தரை, சிவப்பு, கருப்பு பகுதிகளைத் தேன்மெழுகும் குங்கிலியமும் ஏறத்தாழ 4:1 அளவில் உருக்கிய சூடான தடுப்புப் பூச்சால் உலோகமுனைக் கலம் அல்லது துணித் தூரிகையால் மூடி, பெரும் பரப்புகளுக்குக் களிமண்-பசைப் பூச்சு இட்டு, சுண்ணாம்பும் வெல்லமும் சேர்த்த நொதித்த அவுரித் தொட்டியில் பலமுறை குளிரில் அமிழ்த்தி, காற்றில் வெளிப்படுத்தி நீலமாக்கி, மெழுகைக் கொதிநீரில் நீக்கி, காவிரி, வெட்டாறு கரை மணலில் வெயில்-சாண வெளுப்பு செய்தல்.",
    "sources": [
      "Beaulieu, A. de, Manuscript on the Manufacture of Pondicherry Chintz (c. 1734)",
      "Schwartz, P.R., Printing on Cotton at Ahmedabad and the Beaulieu Manuscript (1969)",
      "Balfour-Paul, J., Indigo: Egyptian Mummies to Blue Jeans (1998)",
      "Cardon, D., Natural Dyes: Sources, Tradition, Technology and Science (2007)",
      "Varadarajan, L., South Indian Traditions of Kalamkari (1982)"
    ],
    "content": "---\nslug: technology-wax-and-clay-resist-indigo-vat-immersion-and-riverbank-bleaching-technology\ncategory: technology\nname_en: Wax & Clay Resist, Indigo Vat Immersion & Riverbank Bleaching Technology\nname_ta: மெழுகு மற்றும் களிமண் தடுப்பு, அவுரி நீலத் தொட்டி அமிழ்த்தல் மற்றும் ஆற்றங்கரை வெளுப்புத் தொழில்நுட்பம்\nera: Early Medieval Era to Late Medieval Era\nyear_start: 600\nyear_end: 1850\nthinai: marutham\nsummary_en: How Coromandel chintz makers got blue: every area that must not turn blue (white ground, red and black zones) is covered with a hot resist of beeswax (thaen-mezhugu) melted with dammar resin (kungiliyam) at roughly 4:1, applied with a metal-tipped kalam or a cloth brush, sometimes backed with a clay-and-gum paste on large areas; the waxed cloth is dipped cold, many times over, in a fermented indigo vat (avuri / neeli) where leuco-indigo is held reduced by lime and jaggery, each dip followed by airing so it reoxidises to blue; the wax is then boiled off in a large pot, skimmed for reuse, and the cloth is laid wet on riverbank sand beside the Kaveri and Vettar for repeated sun-and-dung bleaching.\nsummary_ta: சோழமண்டலச் சித்திரத் துணியில் நீலம் பெறும் முறை: நீலம் ஆகக்கூடாத வெண்தரை, சிவப்பு, கருப்பு பகுதிகளைத் தேன்மெழுகும் குங்கிலியமும் ஏறத்தாழ 4:1 அளவில் உருக்கிய சூடான தடுப்புப் பூச்சால் உலோகமுனைக் கலம் அல்லது துணித் தூரிகையால் மூடி, பெரும் பரப்புகளுக்குக் களிமண்-பசைப் பூச்சு இட்டு, சுண்ணாம்பும் வெல்லமும் சேர்த்த நொதித்த அவுரித் தொட்டியில் பலமுறை குளிரில் அமிழ்த்தி, காற்றில் வெளிப்படுத்தி நீலமாக்கி, மெழுகைக் கொதிநீரில் நீக்கி, காவிரி, வெட்டாறு கரை மணலில் வெயில்-சாண வெளுப்பு செய்தல்.\nsources:\n  - Beaulieu, A. de, Manuscript on the Manufacture of Pondicherry Chintz (c. 1734)\n  - Schwartz, P.R., Printing on Cotton at Ahmedabad and the Beaulieu Manuscript (1969)\n  - Balfour-Paul, J., Indigo: Egyptian Mummies to Blue Jeans (1998)\n  - Cardon, D., Natural Dyes: Sources, Tradition, Technology and Science (2007)\n  - Varadarajan, L., South Indian Traditions of Kalamkari (1982)\n---\n\n# Wax & Clay Resist, Indigo Vat Immersion & Riverbank Bleaching Technology\n\nIndigo is a **vat dye**, not a mordant dye. It needs no metal salt, but it cannot be painted easily because it only enters the fibre in its reduced, soluble form. Coromandel dyers therefore made blue by **resist**: they covered what should *not* be blue and dipped the whole cloth.\n\n### 1. The Wax-Dammar Resist\n- **Recipe:** beeswax (*thaen-mezhugu*) melted with **dammar** resin (*kungiliyam*, from *Shorea* or *Vateria indica*) in about **4 parts wax to 1 part resin**. Pure beeswax is soft and cracks unevenly. Resin raises hardness and adhesion so the resist does not peel in the cold vat.\n- **Application:** the mixture is kept molten in a small pot over embers. It is laid on with a **kalam fitted with a metal tip or a tuft of hair**, or with a cloth swab on large areas. Both faces of the cloth are waxed so indigo cannot seep in from the back.\n- **Crackle:** when waxed cloth is handled in the cold vat, the wax cracks and blue veins appear. Fine chintz avoids crackle. Coarse export cloth often shows it.\n\n### 2. Clay-and-Gum Resist\n- On large areas a cheaper **mud resist** was used: fine river clay or fuller's earth mixed with gum, sometimes with lime and jaggery, pressed on and dusted with sawdust or sand. It is thicker and blunter than wax, and is used for broad grounds rather than fine lines.\n\n### 3. The Fermented Indigo Vat\n- **Plant:** *Indigofera tinctoria* (*avuri*, *neeli*). Leaves are steeped and beaten to give indigo paste or cakes.\n- **Vat:** a large buried earthen jar. Indigo, **lime** (calcium hydroxide), **jaggery** or date sugar, and sometimes cassia seed or bran are left to ferment. Bacteria use up the oxygen and reduce blue, insoluble indigo to yellow-green, soluble **leuco-indigo** (indigo white) at pH about 10–11.\n- **Cold dipping:** wax melts above about 60 °C, so the indigo vat must stay cool. The cloth is dipped for several minutes, lifted, and **aired**. Air oxidises leuco-indigo back to blue indigo inside the fibre.\n- **Depth of shade:** light blue needs 2–3 dips. Deep navy needs 10–20 or more, with rests between. Green is yellow painted over blue.\n\n### 4. De-waxing\n- The cloth is boiled in a large pot. Wax floats and is **skimmed off for reuse**. Remaining wax is scrubbed out with hot water and soda or ash lye.\n- Red is usually dyed after blue. The alum areas must be waxed during dipping so lime in the vat does not damage the mordant.\n\n### 5. Riverbank Bleaching\n- Between almost every step the cloth is **bleached on the riverbank**: soaked in **cowdung** (or goat dung) water, spread flat on clean sand, and sprinkled with water many times a day so it stays damp in full sun.\n- Sunlight with moisture makes hydrogen peroxide and other oxidants on the wet cotton. This bleaches the dull pink and yellow stains but does not harm the mordant-bound red or the vat-fixed blue.\n- The sandy banks of the **Kaveri, Vettar and Arasalar** delta rivers, and the river beds near Pulicat, Nagapattinam and Masulipatnam, were known bleaching grounds. Good dyers said the river water itself was part of the secret.\n"
  },
  {
    "slug": "concept-alizarin-chelation-alum-mordanting-and-cotton-cellulose-bonding-chemistry",
    "file": "concept-alizarin-chelation-alum-mordanting-and-cotton-cellulose-bonding-chemistry.md",
    "category": "concept",
    "name_en": "Alizarin Chelation, Alum Mordanting & Cotton Cellulose Bonding Chemistry",
    "name_ta": "அலிசரின் இடுக்கிப் பிணைப்பு, படிகாரச் சாயநிலைப்பு மற்றும் பருத்திச் செல்லுலோஸ் பிணைப்பு வேதியியல்",
    "era": "Timeless (Dye Chemistry and Archaeometry)",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Why chintz red is fast: alizarin (1,2-dihydroxy-9,10-anthraquinone) from chayroot and madder is a bidentate ligand whose 1-hydroxyl and 9-carbonyl oxygens chelate an Al3+ ion in a six-membered ring, and in the classic Turkey-red lake two or more alizarin anions bridge Al3+ and Ca2+ ions into an insoluble aluminium-calcium-alizarin complex; cotton cellulose has only neutral hydroxyl groups and no ionic dye sites, so the tannin pre-mordant first coordinates Al3+ to its galloyl groups and hydrogen-bonds to cellulose, building a cellulose-tannin-Al-alizarin bridge; shade depends on the metal (Al gives red, Fe gives violet-black, Al+Fe gives brown) and HPLC of old chintz detects alizarin with purpurin and Oldenlandia-type methoxy-anthraquinones such as lucidin and rubiadin.",
    "summary_ta": "சித்திரத் துணிச் சிவப்பு நிலைத்திருப்பதன் காரணம்: சாயவேர், மஞ்சிட்டியிலுள்ள அலிசரின் (1,2-டைஹைட்ராக்சி ஆந்த்ரகுவினோன்) தன் 1-ஹைட்ராக்சில், 9-கார்பனில் ஆக்சிஜன்களால் Al3+ அயனியை ஆறு உறுப்பு வளையமாக இடுக்கிப் பிணைக்கிறது; அலுமினியம்-கால்சியம்-அலிசரின் கரையாத கூட்டுப்பொருள் உருவாகிறது; பருத்திச் செல்லுலோசில் அயனித் தளங்கள் இல்லாததால் கடுக்காய் டானின் Al3+ ஐப் பிடித்து செல்லுலோசுடன் ஹைட்ரஜன் பிணைப்பு கொள்கிறது; அலுமினியம் சிவப்பு, இரும்பு ஊதா-கருப்பு, இரண்டும் பழுப்பு தருகின்றன.",
    "sources": [
      "Cardon, D., Natural Dyes: Sources, Tradition, Technology and Science (2007)",
      "Kiel, E.G. & Heertjes, P.M., Metal complexes of alizarin, Journal of the Society of Dyers and Colourists (1963)",
      "Soubayrol, P., Dana, G. & Man, P.P., Aluminium-27 solid-state NMR study of aluminium coordination complexes of alizarin, Magnetic Resonance in Chemistry (1996)",
      "Mouri, C. & Laursen, R., Identification of anthraquinone markers for distinguishing Rubia species in madder-dyed textiles, Microchimica Acta (2012)",
      "Hofenk de Graaff, J.H., The Colourful Past (2004)"
    ],
    "content": "---\nslug: concept-alizarin-chelation-alum-mordanting-and-cotton-cellulose-bonding-chemistry\ncategory: concept\nname_en: Alizarin Chelation, Alum Mordanting & Cotton Cellulose Bonding Chemistry\nname_ta: அலிசரின் இடுக்கிப் பிணைப்பு, படிகாரச் சாயநிலைப்பு மற்றும் பருத்திச் செல்லுலோஸ் பிணைப்பு வேதியியல்\nera: Timeless (Dye Chemistry and Archaeometry)\nyear_start: -300\nyear_end: 2026\nthinai: marutham\nsummary_en: Why chintz red is fast: alizarin (1,2-dihydroxy-9,10-anthraquinone) from chayroot and madder is a bidentate ligand whose 1-hydroxyl and 9-carbonyl oxygens chelate an Al3+ ion in a six-membered ring, and in the classic Turkey-red lake two or more alizarin anions bridge Al3+ and Ca2+ ions into an insoluble aluminium-calcium-alizarin complex; cotton cellulose has only neutral hydroxyl groups and no ionic dye sites, so the tannin pre-mordant first coordinates Al3+ to its galloyl groups and hydrogen-bonds to cellulose, building a cellulose-tannin-Al-alizarin bridge; shade depends on the metal (Al gives red, Fe gives violet-black, Al+Fe gives brown) and HPLC of old chintz detects alizarin with purpurin and Oldenlandia-type methoxy-anthraquinones such as lucidin and rubiadin.\nsummary_ta: சித்திரத் துணிச் சிவப்பு நிலைத்திருப்பதன் காரணம்: சாயவேர், மஞ்சிட்டியிலுள்ள அலிசரின் (1,2-டைஹைட்ராக்சி ஆந்த்ரகுவினோன்) தன் 1-ஹைட்ராக்சில், 9-கார்பனில் ஆக்சிஜன்களால் Al3+ அயனியை ஆறு உறுப்பு வளையமாக இடுக்கிப் பிணைக்கிறது; அலுமினியம்-கால்சியம்-அலிசரின் கரையாத கூட்டுப்பொருள் உருவாகிறது; பருத்திச் செல்லுலோசில் அயனித் தளங்கள் இல்லாததால் கடுக்காய் டானின் Al3+ ஐப் பிடித்து செல்லுலோசுடன் ஹைட்ரஜன் பிணைப்பு கொள்கிறது; அலுமினியம் சிவப்பு, இரும்பு ஊதா-கருப்பு, இரண்டும் பழுப்பு தருகின்றன.\nsources:\n  - Cardon, D., Natural Dyes: Sources, Tradition, Technology and Science (2007)\n  - Kiel, E.G. & Heertjes, P.M., Metal complexes of alizarin, Journal of the Society of Dyers and Colourists (1963)\n  - Soubayrol, P., Dana, G. & Man, P.P., Aluminium-27 solid-state NMR study of aluminium coordination complexes of alizarin, Magnetic Resonance in Chemistry (1996)\n  - Mouri, C. & Laursen, R., Identification of anthraquinone markers for distinguishing Rubia species in madder-dyed textiles, Microchimica Acta (2012)\n  - Hofenk de Graaff, J.H., The Colourful Past (2004)\n---\n\n# Alizarin Chelation, Alum Mordanting & Cotton Cellulose Bonding Chemistry\n\nNatural red on cotton was one of the hardest problems in pre-modern dyeing. Wool and silk are proteins with charged amino and carboxyl groups that hold dyes and metals. **Cotton** is almost pure **cellulose**, a chain of glucose with only neutral hydroxyl groups. Indian dyers solved this centuries before European chemists understood it, and the solution is a layered coordination chemistry.\n\n### 1. Alizarin as a Ligand\n- **Alizarin** is 1,2-dihydroxy-9,10-anthraquinone (C₁₄H₈O₄). The **1-OH** sits next to the **9-C=O** carbonyl.\n- When the 1-OH loses its proton (pKa about 6.8; the 2-OH is about 11), the phenolate oxygen and the carbonyl oxygen grip a metal ion together: a **bidentate chelate** with a stable **six-membered ring**.\n- With **Al³⁺** the complex is bright red. With **Fe³⁺** it is violet to black. With **Ca²⁺** alone it is purple and weak. With Sn⁴⁺ (European, later) it is orange-scarlet.\n\n### 2. The Aluminium-Calcium Lake\n- Classic work on Turkey red and solid-state ²⁷Al NMR support a lake in which **two alizarin anions** (or more) coordinate each Al³⁺, and **Ca²⁺ ions** bridge neighbouring complexes through the 2-O⁻ and carbonyl oxygens. The result is a large, **insoluble Al-Ca-alizarin network** inside the fibre.\n- This explains why Coromandel dyers prized **calcium-rich well water** and added chalk or shell lime to the chayroot bath. Without calcium the red is duller and less fast.\n\n### 3. Bonding to Cellulose: the Tannin Bridge\n1. **Tannin first:** the myrobalan pre-treatment loads the fibre with gallotannins and ellagitannins. These are large polyphenols that **hydrogen-bond** strongly to cellulose hydroxyls and enter the amorphous zones of the fibre.\n2. **Metal second:** painted alum gives Al³⁺, which **coordinates to the galloyl (3,4,5-trihydroxyphenyl) groups** of the tannin. The tannin now carries fixed metal sites.\n3. **Dye third:** in the chayroot boil, alizarin binds the remaining coordination sites of the fixed aluminium.\n- The chain is **cellulose ··· tannin – Al³⁺ – alizarin (– Ca²⁺)**. Each link is weak alone. Together they make a red that survives centuries of washing.\n\n### 4. Iron, Mixed Metals and Shades\n| Mordant painted | Result after chayroot boil |\n|---|---|\n| Alum, strong | deep red |\n| Alum, dilute | pink |\n| Iron (kasim) | black / violet-black |\n| Alum + a little iron | maroon, chocolate brown |\n| None | no fixed colour (cleared by bleaching) |\n\n### 5. Archaeometry\n- **HPLC-DAD and LC-MS** of old Indian chintz detect alizarin, often with **purpurin**, **pseudopurpurin**, **lucidin**, **rubiadin** and methoxy-anthraquinones. The marker pattern helps tell *Oldenlandia* (chayroot) and *Rubia cordifolia* (Indian madder, rich in munjistin) from Western *Rubia tinctorum*.\n- **SEM-EDX** of red areas shows aluminium and calcium together; black lines show iron, often with fibre loss from acid hydrolysis of the cellulose.\n"
  },
  {
    "slug": "concept-sangam-and-medieval-coromandel-chintz-export-trade-and-textile-iconography",
    "file": "concept-sangam-and-medieval-coromandel-chintz-export-trade-and-textile-iconography.md",
    "category": "concept",
    "name_en": "Sangam & Medieval Coromandel Chintz Export Trade & Textile Iconography",
    "name_ta": "சங்ககால மற்றும் இடைக்காலச் சோழமண்டலச் சித்திரத் துணி ஏற்றுமதி வணிகம் மற்றும் துணி உருவக் கலை",
    "era": "Sangam Era to Late Medieval Era",
    "year_start": -100,
    "year_end": 1800,
    "thinai": "neithal",
    "summary_en": "The long arc of painted and resist-dyed Coromandel cotton as a trade good: Periplus-era cotton cloth from Kaveripattinam and Arikamedu, mordant-dyed Indian cotton fragments found at Fustat and Quseir al-Qadim on the Red Sea (radiocarbon 10th-15th century), Coromandel tree-of-life palampores and sarasa cloths cut to Indonesian, Thai and Japanese tastes, Dutch VOC and English EIC factories at Pulicat, Nagapattinam, Porto Novo and Fort St George buying chintz by the bale, and an iconography of temple-car processions, Ramayana and Mahabharata panels, yali and hamsa borders, kalasha and lamp motifs, shared with Vijayanagara and Nayaka mural painting.",
    "summary_ta": "சோழமண்டல வண்ணத் தீட்டிய பருத்தி வணிக வரலாறு: பெரிப்ளஸ் காலக் காவிரிப்பூம்பட்டினம், அரிக்கமேடு பருத்தித் துணி, செங்கடலின் புஸ்டாட், குசைர் அல்-காதிம் கண்டெடுப்புகள், இந்தோனேசிய, தாய், ஜப்பானிய சந்தைகளுக்கான வாழ்க்கை மரப் படுதாக்கள், பழவேற்காடு, நாகப்பட்டினம், பரங்கிப்பேட்டை, சென்னை டச்சு-ஆங்கிலக் கிடங்குகள், தேரோட்டம், இராமாயண-மகாபாரதக் காட்சிகள், யாளி, அன்னம், கலசம், விளக்கு உருவங்கள்.",
    "sources": [
      "Casson, L., The Periplus Maris Erythraei (1989)",
      "Barnes, R., Indian Block-Printed Textiles in Egypt: The Newberry Collection (1997)",
      "Guy, J., Woven Cargoes: Indian Textiles in the East (1998)",
      "Crill, R. (ed.), The Fabric of India (V&A, 2015)",
      "Arasaratnam, S., Merchants, Companies and Commerce on the Coromandel Coast 1650-1740 (1986)"
    ],
    "content": "---\nslug: concept-sangam-and-medieval-coromandel-chintz-export-trade-and-textile-iconography\ncategory: concept\nname_en: Sangam & Medieval Coromandel Chintz Export Trade & Textile Iconography\nname_ta: சங்ககால மற்றும் இடைக்காலச் சோழமண்டலச் சித்திரத் துணி ஏற்றுமதி வணிகம் மற்றும் துணி உருவக் கலை\nera: Sangam Era to Late Medieval Era\nyear_start: -100\nyear_end: 1800\nthinai: neithal\nsummary_en: The long arc of painted and resist-dyed Coromandel cotton as a trade good: Periplus-era cotton cloth from Kaveripattinam and Arikamedu, mordant-dyed Indian cotton fragments found at Fustat and Quseir al-Qadim on the Red Sea (radiocarbon 10th-15th century), Coromandel tree-of-life palampores and sarasa cloths cut to Indonesian, Thai and Japanese tastes, Dutch VOC and English EIC factories at Pulicat, Nagapattinam, Porto Novo and Fort St George buying chintz by the bale, and an iconography of temple-car processions, Ramayana and Mahabharata panels, yali and hamsa borders, kalasha and lamp motifs, shared with Vijayanagara and Nayaka mural painting.\nsummary_ta: சோழமண்டல வண்ணத் தீட்டிய பருத்தி வணிக வரலாறு: பெரிப்ளஸ் காலக் காவிரிப்பூம்பட்டினம், அரிக்கமேடு பருத்தித் துணி, செங்கடலின் புஸ்டாட், குசைர் அல்-காதிம் கண்டெடுப்புகள், இந்தோனேசிய, தாய், ஜப்பானிய சந்தைகளுக்கான வாழ்க்கை மரப் படுதாக்கள், பழவேற்காடு, நாகப்பட்டினம், பரங்கிப்பேட்டை, சென்னை டச்சு-ஆங்கிலக் கிடங்குகள், தேரோட்டம், இராமாயண-மகாபாரதக் காட்சிகள், யாளி, அன்னம், கலசம், விளக்கு உருவங்கள்.\nsources:\n  - Casson, L., The Periplus Maris Erythraei (1989)\n  - Barnes, R., Indian Block-Printed Textiles in Egypt: The Newberry Collection (1997)\n  - Guy, J., Woven Cargoes: Indian Textiles in the East (1998)\n  - Crill, R. (ed.), The Fabric of India (V&A, 2015)\n  - Arasaratnam, S., Merchants, Companies and Commerce on the Coromandel Coast 1650-1740 (1986)\n---\n\n# Sangam & Medieval Coromandel Chintz Export Trade & Textile Iconography\n\nCoromandel cotton is one of the oldest continuous export goods of the Tamil coast. Plain and fine cotton is attested first. Painted and resist-dyed cloth becomes visible in the surviving record from about the 10th century, and dominates the European archives from the 17th.\n\n### 1. Early Evidence (Sangam to Early Medieval)\n- The ***Periplus Maris Erythraei*** (1st century CE) lists cotton cloth among exports of the Tamil ports, and Sangam poems praise cloth \"fine as the slough of a snake\" and \"like vapour\". Arikamedu has yielded dye vats and cloth-trade evidence.\n- Direct proof that *painted* cloth was exported this early is lacking. Sangam texts do mention coloured and patterned garments and flags (see the Pattinappalai text dossier).\n\n### 2. The Red Sea Fragments\n- Thousands of Indian **block-printed and resist-dyed cotton** fragments come from **Fustat** (Old Cairo) and **Quseir al-Qadim**. Radiocarbon dates fall mainly in the **10th–15th centuries**.\n- Most are Gujarati. A smaller group shows the fine **painted-and-mordanted** technique and motifs linked to the south. They prove the mordant chemistry was mature and exported in the Chola and post-Chola centuries.\n\n### 3. Southeast and East Asia\n- Indonesian, Thai and Japanese collections preserve Coromandel cloths made to order: ***sembagi*** and ceremonial hangings in Sulawesi and Sumatra (some radiocarbon-dated to the 14th–15th centuries), **Siamese court cloths** with Thai *kranok* borders painted in India, and Japanese ***sarasa*** valued by tea masters.\n- These cloths show that Coromandel workshops adapted designs to each market while keeping the same kalam and mordant process.\n\n### 4. The Company Period\n- The Dutch **VOC** (Pulicat from 1610, Nagapattinam from 1658), the English **EIC** (Fort St George, 1639; Porto Novo, Cuddalore) and the French (**Pondicherry**) bought chintz and *palampores* (bed-covers with a flowering tree on a hillock) in huge quantities for Europe.\n- Merchant middlemen (*dubashes*, Chettis, Beri Chettis) advanced cash to weavers and painters. Painting villages formed around the factories.\n- The **Beaulieu (c. 1734)** and **Coeurdoux (1742)** reports from Pondicherry are the first detailed European descriptions of the process. They record kadukkai and buffalo milk, kasim, alum, chayroot, wax resist and riverbank bleaching.\n\n### 5. Iconography\n- **Temple hangings:** registers of Ramayana and Mahabharata episodes, Krishna-lila, temple-car (*ther*) processions, and donors at worship, in the same flat style as **Vijayanagara and Nayaka murals** (Lepakshi, Tiruvarur, Kanchipuram).\n- **Border motifs:** *yali* (leonine guardian), *hamsa* (goose), creeper scrolls, *kalasha* pots, lamp columns, and flags.\n- **Export motifs:** tree-of-life, rock-and-wave hillocks, birds and flowering branches shaped by Persian, Chinese and English pattern books.\n"
  },
  {
    "slug": "concept-kadukkai-myrobalan-pre-treatment-and-tannic-acid-fiber-priming-biochemistry",
    "file": "concept-kadukkai-myrobalan-pre-treatment-and-tannic-acid-fiber-priming-biochemistry.md",
    "category": "concept",
    "name_en": "Kadukkai Myrobalan Pre-Treatment & Tannic Acid Fiber Priming Biochemistry",
    "name_ta": "கடுக்காய் முன்பதப்படுத்தல் மற்றும் டானிக் அமில இழை தயார்நிலை உயிர்வேதியியல்",
    "era": "Timeless (Fiber Biochemistry)",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "The first chemical step of kalamkari: raw cotton is scoured of its pectin-wax cuticle by soaking in goat or cowdung water and washing, then steeped in a bath of powdered kadukkai (Terminalia chebula fruit, 20-40 % tannin) stirred into buffalo milk diluted with water, wrung and sun-dried to a pale yellow; chebulagic and chebulinic ellagitannins, gallic acid and corilagin hydrogen-bond to cellulose hydroxyls and later coordinate the iron and aluminium mordants, while buffalo milk casein and fat (about 7-8 % fat, more than cow milk) form a thin protein-lipid film that sizes the surface, slows capillary wicking so kasim and alum lines do not bleed or feather, and adds protein sites that deepen later dye uptake.",
    "summary_ta": "கலம்காரியின் முதல் வேதிப்படி: மூலப் பருத்தியை ஆட்டு அல்லது மாட்டுச் சாணநீரில் ஊறவைத்துக் கழுவி மெழுகு-பெக்டின் மேலடுக்கை நீக்கி, தண்ணீர் கலந்த எருமைப்பாலில் கடுக்காய்த் தூள் (20-40 % டானின்) கலந்த கரைசலில் ஊறவைத்து, பிழிந்து வெயிலில் வெளிர் மஞ்சளாக உலர்த்துதல்; செபுலாஜிக், செபுலினிக் டானின்கள், காலிக் அமிலம் செல்லுலோசுடன் பிணைந்து பின் இரும்பு, படிகாரத்தைப் பிடிக்கின்றன; எருமைப்பால் கேசின், கொழுப்பு மெல்லிய படலமாகி கசிம், படிகாரக் கோடுகள் பரவாமல் தடுக்கின்றன.",
    "sources": [
      "Beaulieu, A. de, Manuscript on the Manufacture of Pondicherry Chintz (c. 1734)",
      "Varadarajan, L., South Indian Traditions of Kalamkari (1982)",
      "Cardon, D., Natural Dyes: Sources, Tradition, Technology and Science (2007)",
      "Juang, L.J. et al., Ellagitannins of Terminalia chebula, Journal of Agricultural and Food Chemistry (2004)",
      "Siddha Materia Medica (Gunapadam), entry on Kadukkai"
    ],
    "content": "---\nslug: concept-kadukkai-myrobalan-pre-treatment-and-tannic-acid-fiber-priming-biochemistry\ncategory: concept\nname_en: Kadukkai Myrobalan Pre-Treatment & Tannic Acid Fiber Priming Biochemistry\nname_ta: கடுக்காய் முன்பதப்படுத்தல் மற்றும் டானிக் அமில இழை தயார்நிலை உயிர்வேதியியல்\nera: Timeless (Fiber Biochemistry)\nyear_start: -300\nyear_end: 2026\nthinai: marutham\nsummary_en: The first chemical step of kalamkari: raw cotton is scoured of its pectin-wax cuticle by soaking in goat or cowdung water and washing, then steeped in a bath of powdered kadukkai (Terminalia chebula fruit, 20-40 % tannin) stirred into buffalo milk diluted with water, wrung and sun-dried to a pale yellow; chebulagic and chebulinic ellagitannins, gallic acid and corilagin hydrogen-bond to cellulose hydroxyls and later coordinate the iron and aluminium mordants, while buffalo milk casein and fat (about 7-8 % fat, more than cow milk) form a thin protein-lipid film that sizes the surface, slows capillary wicking so kasim and alum lines do not bleed or feather, and adds protein sites that deepen later dye uptake.\nsummary_ta: கலம்காரியின் முதல் வேதிப்படி: மூலப் பருத்தியை ஆட்டு அல்லது மாட்டுச் சாணநீரில் ஊறவைத்துக் கழுவி மெழுகு-பெக்டின் மேலடுக்கை நீக்கி, தண்ணீர் கலந்த எருமைப்பாலில் கடுக்காய்த் தூள் (20-40 % டானின்) கலந்த கரைசலில் ஊறவைத்து, பிழிந்து வெயிலில் வெளிர் மஞ்சளாக உலர்த்துதல்; செபுலாஜிக், செபுலினிக் டானின்கள், காலிக் அமிலம் செல்லுலோசுடன் பிணைந்து பின் இரும்பு, படிகாரத்தைப் பிடிக்கின்றன; எருமைப்பால் கேசின், கொழுப்பு மெல்லிய படலமாகி கசிம், படிகாரக் கோடுகள் பரவாமல் தடுக்கின்றன.\nsources:\n  - Beaulieu, A. de, Manuscript on the Manufacture of Pondicherry Chintz (c. 1734)\n  - Varadarajan, L., South Indian Traditions of Kalamkari (1982)\n  - Cardon, D., Natural Dyes: Sources, Tradition, Technology and Science (2007)\n  - Juang, L.J. et al., Ellagitannins of Terminalia chebula, Journal of Agricultural and Food Chemistry (2004)\n  - Siddha Materia Medica (Gunapadam), entry on Kadukkai\n---\n\n# Kadukkai Myrobalan Pre-Treatment & Tannic Acid Fiber Priming Biochemistry\n\nEvery fine kalamkari begins with a pale yellow cloth. That colour is **kadukkai** (*Terminalia chebula*, chebulic myrobalan), the same fruit that Siddha medicine calls the king of drugs. In the dye workshop it is the **primer** without which neither the black nor the red would hold.\n\n### 1. Scouring (Removing the Cuticle)\n- Raw cotton fibres carry a cuticle of **waxes, pectins and proteins** (about 4–6 % of weight). It repels water and blocks mordants.\n- The cloth is soaked overnight in **goat or cowdung water**, beaten on stone, washed in the river and sun-dried, often over several days. Dung bacteria and their enzymes (pectinases), plus mild alkali, break the pectin and lift the wax.\n- European reports from Pondicherry describe repeated soaking and beating until the cloth \"drinks\" water at once.\n\n### 2. The Myrobalan-Milk Bath\n- **Recipe (workshop range):** about 200–250 g of dried kadukkai fruit, stoned and powdered, per litre of **buffalo milk** diluted with an equal volume of water or more. The cloth is steeped for an hour or more, wrung, and dried in sun. Some workshops repeat it.\n- The cloth turns **pale yellow**. This later becomes the base for painted yellow areas too.\n\n### 3. Tannin Biochemistry\n- Dried *T. chebula* fruit holds about **20–40 % hydrolysable tannin**: **chebulagic acid**, **chebulinic acid**, **corilagin**, punicalagin-type ellagitannins, and free **gallic and ellagic acid**.\n- These are large polyphenols with many *ortho*-dihydroxy (catechol) and **galloyl** groups. They bind cellulose through many **hydrogen bonds** and enter the amorphous zones of the fibre.\n- The galloyl groups are strong **metal chelators**. Fe³⁺ gives instant blue-black **ferric tannate** (the karuppu line). Al³⁺ binds as a colourless complex that the chayroot boil later turns red.\n- Without tannin, iron and alum on bare cellulose wash out almost entirely.\n\n### 4. What the Buffalo Milk Does\n- **Anti-bleed sizing:** buffalo milk is richer than cow milk (about **7–8 % fat** and 4 % protein, mostly **casein**). Dried on the cloth, casein and fat form a thin film that **slows capillary wicking**. Kasim and alum stay where the kalam puts them and do not feather along the weave.\n- **Extra binding sites:** casein adds carboxyl and amino groups, a little like making cotton behave more like wool. This deepens the later red and black.\n- **Smooth drawing surface:** after drying, the cloth is often beaten or calendered with a wooden mallet so the kalam glides.\n- Milk also has to be **removed later**. Washing and dung bleaching after the dye boil clear it. If left, it yellows and attracts insects.\n\n### 5. Re-Priming\n- Each wash and bleach strips some tannin. Before later mordant painting, workshops often **re-apply myrobalan or milk** to the areas still to be painted. This is why the full process can take a month or more.\n"
  },
  {
    "slug": "artifact-tapered-bamboo-kalam-pens-wool-reservoir-tips-and-teak-printing-blocks",
    "file": "artifact-tapered-bamboo-kalam-pens-wool-reservoir-tips-and-teak-printing-blocks.md",
    "category": "artifact",
    "name_en": "Tapered Bamboo Kalam Pens, Wool Reservoir Tips & Teak Printing Blocks",
    "name_ta": "கூர்முனை மூங்கில் கலம் எழுதுகோல்கள், கம்பளிச் சேமிப்பு முனைகள் மற்றும் தேக்கு அச்சுக் கட்டைகள்",
    "era": "Early Medieval Era to Late Medieval Era",
    "year_start": 600,
    "year_end": 1900,
    "thinai": "marutham",
    "summary_en": "The tools of the chintz painter: a kalam is a bamboo or date-palm stick 15-20 cm long, cut to a tapered point and split at the tip, with a pad of wool, hair or cotton rag tied about 2-3 cm above the point by cotton thread so the pad acts as an ink reservoir; squeezing the pad between the fingers meters the flow of kasim or alum down the split nib by capillary action, giving lines from hair-fine to 3 mm, while a wide-pad kalam fills areas and a metal-tipped kalam carries hot wax; for repeat borders and export cloth, deep-carved teak (thekku) blocks with wooden handles and felt-backed pads stamp mordant and resist, registered by corner pins.",
    "summary_ta": "சித்திரத் துணி ஓவியரின் கருவிகள்: கலம் என்பது 15-20 செ.மீ நீள மூங்கில் அல்லது ஈச்சங்குச்சி; முனை கூராக்கிப் பிளக்கப்பட்டு, முனைக்கு 2-3 செ.மீ மேலே கம்பளி, முடி அல்லது பருத்தித் துணித் திண்டு நூலால் கட்டப்பட்டு மைச் சேமிப்பாகச் செயல்படுகிறது; விரலால் திண்டை அழுத்தி கசிம், படிகாரம் ஓட்டத்தை நுண்புழைச் செயலால் கட்டுப்படுத்தி மயிரிழைக் கோடு முதல் 3 மி.மீ வரை வரைதல்; அகல முனைக் கலம் பரப்பு நிரப்ப, உலோக முனைக் கலம் சூடான மெழுகுக்கு; ஆழ்ந்த செதுக்கிய தேக்கு அச்சுக் கட்டைகள் எல்லைகளுக்கு.",
    "sources": [
      "Irwin, J. & Hall, M., Indian Painted and Printed Fabrics (1971)",
      "Varadarajan, L., South Indian Traditions of Kalamkari (1982)",
      "Beaulieu, A. de, Manuscript on the Manufacture of Pondicherry Chintz (c. 1734)",
      "Washburn, E.W. / Lucas-Washburn capillary flow equation (1921)",
      "Crill, R., Chintz: Indian Textiles for the West (2008)"
    ],
    "content": "---\nslug: artifact-tapered-bamboo-kalam-pens-wool-reservoir-tips-and-teak-printing-blocks\ncategory: artifact\nname_en: Tapered Bamboo Kalam Pens, Wool Reservoir Tips & Teak Printing Blocks\nname_ta: கூர்முனை மூங்கில் கலம் எழுதுகோல்கள், கம்பளிச் சேமிப்பு முனைகள் மற்றும் தேக்கு அச்சுக் கட்டைகள்\nera: Early Medieval Era to Late Medieval Era\nyear_start: 600\nyear_end: 1900\nthinai: marutham\nsummary_en: The tools of the chintz painter: a kalam is a bamboo or date-palm stick 15-20 cm long, cut to a tapered point and split at the tip, with a pad of wool, hair or cotton rag tied about 2-3 cm above the point by cotton thread so the pad acts as an ink reservoir; squeezing the pad between the fingers meters the flow of kasim or alum down the split nib by capillary action, giving lines from hair-fine to 3 mm, while a wide-pad kalam fills areas and a metal-tipped kalam carries hot wax; for repeat borders and export cloth, deep-carved teak (thekku) blocks with wooden handles and felt-backed pads stamp mordant and resist, registered by corner pins.\nsummary_ta: சித்திரத் துணி ஓவியரின் கருவிகள்: கலம் என்பது 15-20 செ.மீ நீள மூங்கில் அல்லது ஈச்சங்குச்சி; முனை கூராக்கிப் பிளக்கப்பட்டு, முனைக்கு 2-3 செ.மீ மேலே கம்பளி, முடி அல்லது பருத்தித் துணித் திண்டு நூலால் கட்டப்பட்டு மைச் சேமிப்பாகச் செயல்படுகிறது; விரலால் திண்டை அழுத்தி கசிம், படிகாரம் ஓட்டத்தை நுண்புழைச் செயலால் கட்டுப்படுத்தி மயிரிழைக் கோடு முதல் 3 மி.மீ வரை வரைதல்; அகல முனைக் கலம் பரப்பு நிரப்ப, உலோக முனைக் கலம் சூடான மெழுகுக்கு; ஆழ்ந்த செதுக்கிய தேக்கு அச்சுக் கட்டைகள் எல்லைகளுக்கு.\nsources:\n  - Irwin, J. & Hall, M., Indian Painted and Printed Fabrics (1971)\n  - Varadarajan, L., South Indian Traditions of Kalamkari (1982)\n  - Beaulieu, A. de, Manuscript on the Manufacture of Pondicherry Chintz (c. 1734)\n  - Washburn, E.W. / Lucas-Washburn capillary flow equation (1921)\n  - Crill, R., Chintz: Indian Textiles for the West (2008)\n---\n\n# Tapered Bamboo Kalam Pens, Wool Reservoir Tips & Teak Printing Blocks\n\nThe **kalam** gives kalamkari its name. It is a deceptively simple tool: a pointed stick with a soft pad, but it is really a **capillary ink-feed system** like a modern fountain pen.\n\n### 1. Construction\n1. **Shaft:** a straight length of **bamboo** or **date-palm** (*eecham*) rib, about **15–20 cm** long and 5–10 mm thick. Bamboo is preferred for its straight hollow-free outer wall near the node.\n2. **Point:** one end is cut to a long taper and shaved to a point. For drawing, the tip is **split** 5–10 mm with a knife, like a quill nib, so liquid can run in the slit.\n3. **Reservoir:** a pad of **sheep's wool**, human hair or soft cotton rag is wound about **2–3 cm above the point** and tied tight with cotton thread. Some painters use a ball of wool held inside a cut cloth wrapper.\n4. **Sizes:** each painter keeps a set: fine nibs for faces and outlines, medium for floral work, and **broad pad kalams** (with a thick wool ball and a blunt tip) for filling areas with alum or yellow.\n\n### 2. How the Reservoir Works\n- The pad is dipped in kasim or alum and soaks up several millilitres. Wool fibres have many small gaps, so liquid is held by **capillary forces**.\n- The split nib is a narrow channel. Liquid flows down it by **capillary action** (the Lucas-Washburn flow: speed rises with channel width and surface tension, and falls with viscosity). It reaches the cloth only where the nib touches.\n- **Metering by hand:** the painter **squeezes the pad** between thumb and forefinger. More pressure pushes more liquid down. The painter controls line width with pressure and nib angle, from **hair-fine to about 3 mm**.\n- Gum in the mordant raises viscosity and stops blots. The milk-myrobalan sizing on the cloth (see the kadukkai concept dossier) stops the line feathering once it lands.\n\n### 3. The Wax Kalam\n- For wax resist, a kalam is fitted with an **iron or copper tip** with a small hollow or a wound coil of wire holding a tuft of hair. Metal holds heat so molten wax-dammar does not freeze in the nib. It is dipped repeatedly into a small pot kept warm over embers.\n\n### 4. Teak Printing Blocks\n- For repeating borders and large export orders, painters used **hand-carved blocks** of **teak** (*thekku*) or other close-grained hardwood, about 5–25 cm across and 5–8 cm thick, with a carved handle and **air holes** drilled through so trapped air does not blur the print.\n- The design is carved **deep (5–10 mm)** so thickened mordant or resist sits on raised surfaces. Fine lines use inserted **brass strips**.\n- Mordant or resist is spread on a **felt or blanket pad** on a tray (see the block-printing tray in earlier dossiers). The printer presses the block on the pad, then on the cloth, and strikes it with the fist. **Corner pins** or dots on the block guide each repeat.\n- Machilipatnam-style work often combines **block-printed outlines** with **kalam-painted infill**. The South Indian temple-cloth tradition (Srikalahasti, Coromandel temple towns) stays mainly freehand.\n\n### 5. Survival\n- Kalams are cheap and perishable, and none survive from early periods. Old blocks survive in workshops and museums. Tool marks on cloth (nib splits, re-dip blobs, pad pressure changes) can still be seen under magnification on 17th–18th-century chintz.\n"
  },
  {
    "slug": "artifact-painted-chintz-temple-hangings-canopies-and-vegetable-dyed-calico-bolts",
    "file": "artifact-painted-chintz-temple-hangings-canopies-and-vegetable-dyed-calico-bolts.md",
    "category": "artifact",
    "name_en": "Painted Chintz Temple Hangings, Canopies & Vegetable-Dyed Calico Bolts",
    "name_ta": "வண்ணம் தீட்டிய கோயில் தொங்கு திரைகள், விதானங்கள் மற்றும் தாவரச் சாயப் பருத்தித் துணிச் சுருள்கள்",
    "era": "Late Medieval Era",
    "year_start": 1300,
    "year_end": 1850,
    "thinai": "marutham",
    "summary_en": "The surviving object types of Coromandel painted cotton: temple hangings (kalamkari panels several metres long) arranged in horizontal registers of Ramayana, Mahabharata and Bhagavata episodes with Tamil or Telugu captions, used as backdrops behind deities and around shrines during festivals; square and rectangular vitanam canopies stretched over processional images and temple-car seats with a central lotus medallion, concentric bands of hamsa geese and yali and a fringe of hanging flags; tree-of-life palampores; and long vegetable-dyed calico bolts (about 10-20 m per piece) of the 17th-18th century export trade, sold by the corge of twenty pieces and stamped with company bale marks.",
    "summary_ta": "சோழமண்டல வண்ணத் தீட்டிய பருத்தியின் வகைகள்: இராமாயண, மகாபாரத, பாகவதக் காட்சிகள் தமிழ், தெலுங்கு விளக்க வரிகளுடன் கிடைமட்ட வரிசைகளாக அமைந்த பல மீட்டர் நீளக் கோயில் தொங்கு திரைகள்; உற்சவ மூர்த்தி, தேர் இருக்கைக்கு மேல் விரிக்கும் நடுவில் தாமரை, அன்னம், யாளி வளையங்கள், தொங்கும் கொடிக் குஞ்சங்கள் கொண்ட விதானங்கள்; வாழ்க்கை மரப் படுதாக்கள்; இருபது துண்டு 'கோர்ஜ்' கணக்கில் விற்ற 10-20 மீ நீளத் தாவரச் சாயப் பருத்திச் சுருள்கள்.",
    "sources": [
      "Irwin, J. & Hall, M., Indian Painted and Printed Fabrics (1971)",
      "Guy, J., Woven Cargoes: Indian Textiles in the East (1998)",
      "Crill, R., Chintz: Indian Textiles for the West (2008)",
      "Hadaway, W.S., Cotton Painting and Printing in the Madras Presidency (1917)",
      "Victoria and Albert Museum and Calico Museum of Textiles, Ahmedabad, kalamkari temple-cloth collections"
    ],
    "content": "---\nslug: artifact-painted-chintz-temple-hangings-canopies-and-vegetable-dyed-calico-bolts\ncategory: artifact\nname_en: Painted Chintz Temple Hangings, Canopies & Vegetable-Dyed Calico Bolts\nname_ta: வண்ணம் தீட்டிய கோயில் தொங்கு திரைகள், விதானங்கள் மற்றும் தாவரச் சாயப் பருத்தித் துணிச் சுருள்கள்\nera: Late Medieval Era\nyear_start: 1300\nyear_end: 1850\nthinai: marutham\nsummary_en: The surviving object types of Coromandel painted cotton: temple hangings (kalamkari panels several metres long) arranged in horizontal registers of Ramayana, Mahabharata and Bhagavata episodes with Tamil or Telugu captions, used as backdrops behind deities and around shrines during festivals; square and rectangular vitanam canopies stretched over processional images and temple-car seats with a central lotus medallion, concentric bands of hamsa geese and yali and a fringe of hanging flags; tree-of-life palampores; and long vegetable-dyed calico bolts (about 10-20 m per piece) of the 17th-18th century export trade, sold by the corge of twenty pieces and stamped with company bale marks.\nsummary_ta: சோழமண்டல வண்ணத் தீட்டிய பருத்தியின் வகைகள்: இராமாயண, மகாபாரத, பாகவதக் காட்சிகள் தமிழ், தெலுங்கு விளக்க வரிகளுடன் கிடைமட்ட வரிசைகளாக அமைந்த பல மீட்டர் நீளக் கோயில் தொங்கு திரைகள்; உற்சவ மூர்த்தி, தேர் இருக்கைக்கு மேல் விரிக்கும் நடுவில் தாமரை, அன்னம், யாளி வளையங்கள், தொங்கும் கொடிக் குஞ்சங்கள் கொண்ட விதானங்கள்; வாழ்க்கை மரப் படுதாக்கள்; இருபது துண்டு 'கோர்ஜ்' கணக்கில் விற்ற 10-20 மீ நீளத் தாவரச் சாயப் பருத்திச் சுருள்கள்.\nsources:\n  - Irwin, J. & Hall, M., Indian Painted and Printed Fabrics (1971)\n  - Guy, J., Woven Cargoes: Indian Textiles in the East (1998)\n  - Crill, R., Chintz: Indian Textiles for the West (2008)\n  - Hadaway, W.S., Cotton Painting and Printing in the Madras Presidency (1917)\n  - Victoria and Albert Museum and Calico Museum of Textiles, Ahmedabad, kalamkari temple-cloth collections\n---\n\n# Painted Chintz Temple Hangings, Canopies & Vegetable-Dyed Calico Bolts\n\nBecause cotton decays fast in a hot, damp climate, almost all surviving Coromandel painted cloth dates from after about **1500**, and most of it survived abroad. Still, the object types are clear, and they reflect older uses described in Tamil texts.\n\n### 1. Temple Hangings\n- **Format:** long panels, often **3–9 m** long and 1–3 m high, divided into **horizontal registers** like a picture-book. Each panel is a story: the Ramayana, Mahabharata, Bhagavata Purana, or temple legends (*sthala-purana*).\n- **Captions** in Tamil or Telugu are written above scenes with the same kasim kalam.\n- **Use:** hung behind deities (*tirai*), around the *mandapa* during festivals, and as backdrops for storytelling and shadow-puppet-like recitation. They are temporary, washable, and renewed for each festival season.\n- **Palette:** iron black outlines, alum-madder red ground, indigo blue, yellow from myrobalan flowers, green from yellow over blue. The red ground is typical of South Indian temple cloth.\n\n### 2. Vitanam Canopies\n- Square or rectangular canopies (*vitanam*, *mel-kattu*) stretched over the processional image (*utsava-murti*) on its palanquin or temple car, or over a shrine.\n- **Layout:** a central **lotus medallion** (seen from below, it looks like a flower opening over the deity), then concentric bands of **hamsa geese**, **yali**, creepers and dancers, then a fringe of hanging cloth flags or tassels.\n- The same layout is carved in stone on temple ceilings. The cloth canopy is the portable version.\n\n### 3. Palampores and Flags\n- **Palampores** (from *palangposh*, bed-cover) show a flowering tree on a rocky hillock. They were made for Europe and Persia, but some temple cloths share the motif.\n- **Banners and flags** (*kodi*) for temple cars and festivals show the deity's emblem (bull, lion, Garuda, fish) on red or white ground.\n\n### 4. Calico Bolts\n- The export trade sold **lengths of cloth** called *pieces*, about **10–20 m** long and 1 m wide, folded and pressed into bales. Price and count were reckoned by the **corge** (*kori*, a score of 20 pieces).\n- **Grades:** *moorees* (fine white), *salampores*, *longcloth*, *ginghams*, painted *chintz*, and red-dyed **chayroot cloth** sold to Southeast Asia.\n- Bales were stamped with **company marks** and painters' or merchants' marks. Some bolts were left unpainted at the ends with **inspection stamps**.\n\n### 5. Survival and Study\n- The best collections are in the Victoria and Albert Museum, the British Museum, the Calico Museum (Ahmedabad), the Rijksmuseum, and Indonesian and Japanese temple and family collections. Radiocarbon has dated some Coromandel cloths found in Indonesia to the **14th–15th centuries**.\n"
  },
  {
    "slug": "place-kodali-karuppur-ancient-chola-wax-resist-and-kalamkari-haven",
    "file": "place-kodali-karuppur-ancient-chola-wax-resist-and-kalamkari-haven.md",
    "category": "place",
    "name_en": "Kodali Karuppur: Ancient Chola Wax-Resist & Kalamkari Haven",
    "name_ta": "கோடாலி கருப்பூர்: பண்டைச் சோழ மெழுகுத் தடுப்பு மற்றும் கலம்காரி மையம்",
    "era": "Chola Era to Thanjavur Maratha Era",
    "year_start": 850,
    "year_end": 1850,
    "thinai": "marutham",
    "summary_en": "Kodali Karuppur, a village near Kumbakonam in the Kaveri delta (Thanjavur district), gives its name to a unique royal hybrid textile: a sari or court cloth first woven on the loom with gold zari brocade borders and buttas, then hand-painted with the kalam and wax-resisted and dyed with indigo, chayroot red and iron black between the gold areas, so that loom-woven zari and kalamkari mordant painting appear on one fabric; the surviving pieces were made for the Thanjavur Maratha court in the 18th-19th century, and local tradition and regional dyeing history connect the delta wax-resist workshops to older Chola-period textile villages along the Kaveri, Arasalar and Vettar.",
    "summary_ta": "கும்பகோணம் அருகிலுள்ள காவிரிப் படுகைக் கிராமம் கோடாலி கருப்பூர் ஒரு தனித்துவ அரசக் கலப்புத் துணிக்குப் பெயர் தந்தது: முதலில் தறியில் பொன் சரிகைக் கரை, புட்டாக்களுடன் நெய்து, பின் சரிகைப் பகுதிகளுக்கு இடையே கலத்தால் வரைந்து, மெழுகுத் தடுப்பிட்டு அவுரி நீலம், சாயவேர்ச் சிவப்பு, இரும்புக் கருப்பு சாயமேற்றி, நெசவுச் சரிகையும் கலம்காரியும் ஒரே துணியில்; 18-19ஆம் நூற்றாண்டுத் தஞ்சை மராட்டிய அரசவைக்காகச் செய்யப்பட்டவை; காவிரி, அரசலாறு, வெட்டாறு கரையின் பழைய சோழக் கால நெசவுக் கிராமங்களுடன் தொடர்புடையது.",
    "sources": [
      "Irwin, J. & Hall, M., Indian Painted and Printed Fabrics (1971), entry on Kodali Karuppur saris",
      "Hadaway, W.S., Cotton Painting and Printing in the Madras Presidency (1917)",
      "Varadarajan, L., South Indian Traditions of Kalamkari (1982)",
      "Calico Museum of Textiles, Ahmedabad, Kodali Karuppur textile collection",
      "Thanjavur District Gazetteer (Madras District Gazetteers)"
    ],
    "content": "---\nslug: place-kodali-karuppur-ancient-chola-wax-resist-and-kalamkari-haven\ncategory: place\nname_en: Kodali Karuppur: Ancient Chola Wax-Resist & Kalamkari Haven\nname_ta: கோடாலி கருப்பூர்: பண்டைச் சோழ மெழுகுத் தடுப்பு மற்றும் கலம்காரி மையம்\nera: Chola Era to Thanjavur Maratha Era\nyear_start: 850\nyear_end: 1850\nthinai: marutham\nsummary_en: Kodali Karuppur, a village near Kumbakonam in the Kaveri delta (Thanjavur district), gives its name to a unique royal hybrid textile: a sari or court cloth first woven on the loom with gold zari brocade borders and buttas, then hand-painted with the kalam and wax-resisted and dyed with indigo, chayroot red and iron black between the gold areas, so that loom-woven zari and kalamkari mordant painting appear on one fabric; the surviving pieces were made for the Thanjavur Maratha court in the 18th-19th century, and local tradition and regional dyeing history connect the delta wax-resist workshops to older Chola-period textile villages along the Kaveri, Arasalar and Vettar.\nsummary_ta: கும்பகோணம் அருகிலுள்ள காவிரிப் படுகைக் கிராமம் கோடாலி கருப்பூர் ஒரு தனித்துவ அரசக் கலப்புத் துணிக்குப் பெயர் தந்தது: முதலில் தறியில் பொன் சரிகைக் கரை, புட்டாக்களுடன் நெய்து, பின் சரிகைப் பகுதிகளுக்கு இடையே கலத்தால் வரைந்து, மெழுகுத் தடுப்பிட்டு அவுரி நீலம், சாயவேர்ச் சிவப்பு, இரும்புக் கருப்பு சாயமேற்றி, நெசவுச் சரிகையும் கலம்காரியும் ஒரே துணியில்; 18-19ஆம் நூற்றாண்டுத் தஞ்சை மராட்டிய அரசவைக்காகச் செய்யப்பட்டவை; காவிரி, அரசலாறு, வெட்டாறு கரையின் பழைய சோழக் கால நெசவுக் கிராமங்களுடன் தொடர்புடையது.\nsources:\n  - Irwin, J. & Hall, M., Indian Painted and Printed Fabrics (1971), entry on Kodali Karuppur saris\n  - Hadaway, W.S., Cotton Painting and Printing in the Madras Presidency (1917)\n  - Varadarajan, L., South Indian Traditions of Kalamkari (1982)\n  - Calico Museum of Textiles, Ahmedabad, Kodali Karuppur textile collection\n  - Thanjavur District Gazetteer (Madras District Gazetteers)\n---\n\n# Kodali Karuppur: Ancient Chola Wax-Resist & Kalamkari Haven\n\n**Kodali Karuppur** (Kodalikaruppur) lies a few kilometres from **Kumbakonam** in the Kaveri delta, the old Chola heartland. Its name survives in textile history for one of the rarest Indian fabrics: cloth that is both **woven brocade** and **painted, resist-dyed kalamkari**.\n\n### 1. The Hybrid Technique\n1. **Weaving:** the base is fine cotton, woven on a pit loom with **gold zari** (gilt silver thread) supplementary-weft **borders, end-panels and small buttas** (motifs) placed where the final design needs them.\n2. **Priming:** the woven cloth is primed with myrobalan and milk, avoiding damage to the zari.\n3. **Painting and resist:** with the kalam, the painter draws outlines in kasim and paints alum for red. Areas meant to stay white or red are covered with **wax resist**, and the cloth is dipped in **indigo**.\n4. **Dyeing and clearing:** chayroot boil, washing and careful bleaching. Gold thread survives the process because the silver core is gilt and the dye baths are mild.\n- The result is a fabric where **zari glints inside painted ground**, and painted creepers run into woven gold. The skill needed to plan weaving and painting so they meet exactly made these cloths very costly.\n\n### 2. Court Patronage\n- Surviving Kodali Karuppur saris and court cloths (Calico Museum, Ahmedabad, and others) were made for the **Thanjavur Maratha** rulers (1674–1855), who used them as royal dress and gifts. Production seems to have stopped after the kingdom was annexed in 1855.\n\n### 3. The Chola Background\n- The Kaveri delta was a great weaving region in the **Chola period (9th–13th centuries)**. Inscriptions of Kumbakonam, Thanjavur and Darasuram temples name weaver groups, loom taxes and cloth gifts (see the text dossier).\n- The \"ancient Chola\" link of Kodali Karuppur is a **reconstruction**: the hybrid sari is documented only from the Maratha period. But the delta's dyers, bleaching banks and weaving villages are much older, and the technique draws on that long base.\n\n### 4. Why the Delta?\n- **Water:** soft river water for bleaching, and calcium-rich well water for chayroot red.\n- **Sand banks:** the wide sand beds of the **Kaveri, Arasalar and Vettar** made bleaching grounds.\n- **Raw materials:** chayroot from coastal sands near Nagapattinam and Tranquebar, indigo from the delta fields, and myrobalan from the Western Ghats via the Kaveri route.\n- **Patrons:** temple towns (Kumbakonam, Thiruvarur, Thanjavur) and a royal court close by.\n\n### 5. Legacy\n- Kodali Karuppur cloth is now known only from museum pieces, but it shows that South Indian dyers could combine the loom and the kalam at the highest level.\n"
  },
  {
    "slug": "institution-ezhuthup-pudavai-artisan-guilds-and-temple-vastra-painting-patronage",
    "file": "institution-ezhuthup-pudavai-artisan-guilds-and-temple-vastra-painting-patronage.md",
    "category": "institution",
    "name_en": "Ezhuthup-Pudavai Artisan Guilds & Temple Vastra Painting Patronage",
    "name_ta": "எழுத்துப் புடவை கைவினைஞர் குழுக்கள் மற்றும் கோயில் வஸ்திர ஓவியப் புரவலம்",
    "era": "Chola Era to Late Medieval Era",
    "year_start": 900,
    "year_end": 1800,
    "thinai": "marutham",
    "summary_en": "The social organisation behind painted cloth: ezhuthu-p-pudavai (written or painted cloth) and chithira-p-pudavai were made by hereditary dyer and painter families (chayakkarar, chitrakarar) working beside Kaikkolar and Saliyar weaver communities and the Nanadesi and Ainnurruvar merchant guilds; temples were the steady patrons, commissioning painted tirai screens, vitanam canopies and kodi banners for festivals and holding endowments in paddy or gold whose interest paid for periodic renewal of cloth (vastra-dana, tiru-p-parivattam); medieval guild assemblies fixed standards, shared bleaching grounds and arbitrated disputes, and later Nayaka and Company-era painters' headmen contracted export orders.",
    "summary_ta": "வண்ணத் தீட்டிய துணியின் சமூக அமைப்பு: எழுத்துப் புடவை, சித்திரப் புடவைகளைப் பரம்பரைச் சாயக்காரர், சித்திரக்காரர் குடும்பங்கள் கைக்கோளர், சாலியர் நெசவாளர்களுடனும் நானாதேசி, ஐந்நூற்றுவர் வணிகக் குழுக்களுடனும் இணைந்து செய்தனர்; கோயில்கள் திருவிழாத் திரைகள், விதானங்கள், கொடிகளுக்கு நிலையான புரவலர்கள்; நெல், பொன் நிவந்தங்களின் வட்டியால் திருப்பரிவட்டம், வஸ்திர தானம் புதுப்பித்தல்; குழுச் சபைகள் தரம் நிர்ணயித்து, வெளுப்புத் தளங்களைப் பகிர்ந்து, வழக்குகளைத் தீர்த்தன.",
    "sources": [
      "South Indian Inscriptions (SII), Archaeological Survey of India, vols. II-XXVI",
      "Hall, K.R., Trade and Statecraft in the Age of the Colas (1980)",
      "Mines, M., The Warrior Merchants: Textiles, Trade and Territory in South India (1984)",
      "Ramaswamy, V., Textiles and Weavers in Medieval South India (1985)",
      "Karashima, N. (ed.), Ancient and Medieval Commercial Activities in the Indian Ocean: Testimony of Inscriptions and Ceramic-sherds (2002)"
    ],
    "content": "---\nslug: institution-ezhuthup-pudavai-artisan-guilds-and-temple-vastra-painting-patronage\ncategory: institution\nname_en: Ezhuthup-Pudavai Artisan Guilds & Temple Vastra Painting Patronage\nname_ta: எழுத்துப் புடவை கைவினைஞர் குழுக்கள் மற்றும் கோயில் வஸ்திர ஓவியப் புரவலம்\nera: Chola Era to Late Medieval Era\nyear_start: 900\nyear_end: 1800\nthinai: marutham\nsummary_en: The social organisation behind painted cloth: ezhuthu-p-pudavai (written or painted cloth) and chithira-p-pudavai were made by hereditary dyer and painter families (chayakkarar, chitrakarar) working beside Kaikkolar and Saliyar weaver communities and the Nanadesi and Ainnurruvar merchant guilds; temples were the steady patrons, commissioning painted tirai screens, vitanam canopies and kodi banners for festivals and holding endowments in paddy or gold whose interest paid for periodic renewal of cloth (vastra-dana, tiru-p-parivattam); medieval guild assemblies fixed standards, shared bleaching grounds and arbitrated disputes, and later Nayaka and Company-era painters' headmen contracted export orders.\nsummary_ta: வண்ணத் தீட்டிய துணியின் சமூக அமைப்பு: எழுத்துப் புடவை, சித்திரப் புடவைகளைப் பரம்பரைச் சாயக்காரர், சித்திரக்காரர் குடும்பங்கள் கைக்கோளர், சாலியர் நெசவாளர்களுடனும் நானாதேசி, ஐந்நூற்றுவர் வணிகக் குழுக்களுடனும் இணைந்து செய்தனர்; கோயில்கள் திருவிழாத் திரைகள், விதானங்கள், கொடிகளுக்கு நிலையான புரவலர்கள்; நெல், பொன் நிவந்தங்களின் வட்டியால் திருப்பரிவட்டம், வஸ்திர தானம் புதுப்பித்தல்; குழுச் சபைகள் தரம் நிர்ணயித்து, வெளுப்புத் தளங்களைப் பகிர்ந்து, வழக்குகளைத் தீர்த்தன.\nsources:\n  - South Indian Inscriptions (SII), Archaeological Survey of India, vols. II-XXVI\n  - Hall, K.R., Trade and Statecraft in the Age of the Colas (1980)\n  - Mines, M., The Warrior Merchants: Textiles, Trade and Territory in South India (1984)\n  - Ramaswamy, V., Textiles and Weavers in Medieval South India (1985)\n  - Karashima, N. (ed.), Ancient and Medieval Commercial Activities in the Indian Ocean: Testimony of Inscriptions and Ceramic-sherds (2002)\n---\n\n# Ezhuthup-Pudavai Artisan Guilds & Temple Vastra Painting Patronage\n\nPainted cloth was never made by lone artists. It needed weavers, bleachers, dyers, painters and merchants, plus a steady buyer. In medieval Tamil country that buyer was very often the **temple**.\n\n### 1. The Name: Ezhuthu-p-Pudavai\n- Tamil *eḻuttu* means both **writing and drawing**, and *puṭavai* means a length of cloth. *Eḻuttu-p-puṭavai* is \"drawn cloth\", and *chithira-p-puṭavai* or *chithira-āṭai* is \"picture cloth\". The same verb is used for writing palm-leaf texts and painting temple walls. A painter \"writes\" a cloth.\n- Earlier, Sangam and epic texts mention painted or patterned garments and painted flags (see the text dossiers).\n\n### 2. Artisan Communities\n- **Dyers** (*chāyakkārar*, from *chāyam*, dye) and **painters** (*chitrakārar*) worked as hereditary families. Skills passed father to son, with women doing much of the priming, washing and bleaching.\n- **Weavers:** the **Kaikkolar** (Sengunthar) and **Saliyar** communities wove the cotton and were closely tied to temples. Kaikkolar are recorded in Chola inscriptions as temple servants, soldiers and weavers.\n- **Merchants:** the **Ainnurruvar** (the \"Five Hundred\") and **Nanadesi** merchant bodies, and local *nagaram* assemblies, carried cloth inland and overseas.\n\n### 3. Temple Patronage\n- Temples needed cloth constantly: **robes for deities** (*tiru-p-parivattam*), **screens** (*tirai*), **canopies** (*vitanam*), **banners** (*kodi*), and cloth for festival cars.\n- **Endowments (*nivantam*):** donors gave land, paddy or gold to a temple. The interest (in paddy or coin) paid for periodic **renewal of cloth** and the wages of the makers. Chola and later inscriptions record gifts \"for cloth for the deity\" and for canopies.\n- **Vastra-dana** (gift of cloth) was a merit-making act for kings, queens and merchants.\n\n### 4. Guild Functions (Reconstruction)\n- Inscriptions show weaver and merchant bodies as **corporate assemblies** with seals, banners and rules. By analogy, painted-cloth makers working in the same streets would have shared:\n  - **Standards** of cloth length, thread count and colour fastness;\n  - **Common resources**: kasim pots, indigo vats and **riverbank bleaching grounds**;\n  - **Arbitration** of disputes and **tax negotiation** with the state and temple;\n  - **Ritual status**: the right to carry a banner or receive honours at festivals.\n- No surviving charter is known to be addressed only to *painters*. The specific \"painters' guild charter\" is therefore a **reconstruction** from weaver, dyer and merchant records.\n\n### 5. Later Periods\n- Under the **Vijayanagara and Nayaka** rulers, temple cloth painting flourished (Srikalahasti, Kanchipuram, Thanjavur). In the **Company period**, painters' headmen and Chetti brokers took cash advances for export orders, and whole painting villages worked to contract.\n"
  },
  {
    "slug": "text-sangam-pattinappalai-and-chola-epigraphs-on-painted-canopies-and-cloth-taxes",
    "file": "text-sangam-pattinappalai-and-chola-epigraphs-on-painted-canopies-and-cloth-taxes.md",
    "category": "text",
    "name_en": "Sangam Pattinappalai & Chola Epigraphs on Painted Canopies & Cloth Taxes",
    "name_ta": "சங்கப் பட்டினப்பாலை மற்றும் சோழக் கல்வெட்டுகளில் வண்ண விதானங்களும் துணி வரிகளும்",
    "era": "Sangam Era to Chola Era",
    "year_start": -100,
    "year_end": 1280,
    "thinai": "neithal",
    "summary_en": "Textual evidence for painted cloth and its taxation: Kadiyalur Uruttirangannanar's Pattinappalai (Pattuppattu, praising Karikal Chola's port Kaveripoompattinam) describes a skyline of many kinds of flags and banners over temples, ships, toddy shops and merchant houses, and canopied mansions; Chola stone inscriptions in Tamil grantha record temple gifts of vitanam canopies and cloth for deities, and list textile levies such as tari-irai (tax per loom), tari-kkurai, pattadai-nulayam (yarn and silk-cloth dues) and chekku-irai alongside dues on dyers, with exemptions granted to temple weavers; read together they show cloth as both sacred offering and taxable craft in the Kaveri delta.",
    "summary_ta": "வண்ணத் துணி, அதன் வரி பற்றிய நூல்சான்று: கடியலூர் உருத்திரங்கண்ணனாரின் பட்டினப்பாலை (பத்துப்பாட்டு, கரிகால் சோழனின் காவிரிப்பூம்பட்டினத்தைப் போற்றுவது) கோயில், கப்பல், கள்ளுக்கடை, வணிகர் மனைகளின் மேல் பலவகைக் கொடிகள், விதானம் கொண்ட மாளிகைகளை விவரிக்கிறது; சோழக் கல்வெட்டுகள் கோயிலுக்கு விதானம், திருப்பரிவட்டம் கொடைகளையும், தறியிறை, தறிக்கூறை, பட்டடை நூலாயம் போன்ற துணி வரிகளையும், கோயில் நெசவாளர் வரிவிலக்கையும் பதிவு செய்கின்றன.",
    "sources": [
      "Pattinappalai, Kadiyalur Uruttirangannanar (Pattuppattu), ed. U.V. Swaminatha Iyer",
      "Chelliah, J.V., Pattupattu: Ten Tamil Idylls (English translation, 1946)",
      "South Indian Inscriptions (SII), vols. II (Thanjavur), III, XIII, XIX",
      "Subbarayalu, Y., South India under the Cholas (2012)",
      "Karashima, N., Hall, K.R. et al., studies of Chola tax terminology"
    ],
    "content": "---\nslug: text-sangam-pattinappalai-and-chola-epigraphs-on-painted-canopies-and-cloth-taxes\ncategory: text\nname_en: Sangam Pattinappalai & Chola Epigraphs on Painted Canopies & Cloth Taxes\nname_ta: சங்கப் பட்டினப்பாலை மற்றும் சோழக் கல்வெட்டுகளில் வண்ண விதானங்களும் துணி வரிகளும்\nera: Sangam Era to Chola Era\nyear_start: -100\nyear_end: 1280\nthinai: neithal\nsummary_en: Textual evidence for painted cloth and its taxation: Kadiyalur Uruttirangannanar's Pattinappalai (Pattuppattu, praising Karikal Chola's port Kaveripoompattinam) describes a skyline of many kinds of flags and banners over temples, ships, toddy shops and merchant houses, and canopied mansions; Chola stone inscriptions in Tamil grantha record temple gifts of vitanam canopies and cloth for deities, and list textile levies such as tari-irai (tax per loom), tari-kkurai, pattadai-nulayam (yarn and silk-cloth dues) and chekku-irai alongside dues on dyers, with exemptions granted to temple weavers; read together they show cloth as both sacred offering and taxable craft in the Kaveri delta.\nsummary_ta: வண்ணத் துணி, அதன் வரி பற்றிய நூல்சான்று: கடியலூர் உருத்திரங்கண்ணனாரின் பட்டினப்பாலை (பத்துப்பாட்டு, கரிகால் சோழனின் காவிரிப்பூம்பட்டினத்தைப் போற்றுவது) கோயில், கப்பல், கள்ளுக்கடை, வணிகர் மனைகளின் மேல் பலவகைக் கொடிகள், விதானம் கொண்ட மாளிகைகளை விவரிக்கிறது; சோழக் கல்வெட்டுகள் கோயிலுக்கு விதானம், திருப்பரிவட்டம் கொடைகளையும், தறியிறை, தறிக்கூறை, பட்டடை நூலாயம் போன்ற துணி வரிகளையும், கோயில் நெசவாளர் வரிவிலக்கையும் பதிவு செய்கின்றன.\nsources:\n  - Pattinappalai, Kadiyalur Uruttirangannanar (Pattuppattu), ed. U.V. Swaminatha Iyer\n  - Chelliah, J.V., Pattupattu: Ten Tamil Idylls (English translation, 1946)\n  - South Indian Inscriptions (SII), vols. II (Thanjavur), III, XIII, XIX\n  - Subbarayalu, Y., South India under the Cholas (2012)\n  - Karashima, N., Hall, K.R. et al., studies of Chola tax terminology\n---\n\n# Sangam Pattinappalai & Chola Epigraphs on Painted Canopies & Cloth Taxes\n\nThere is no ancient Tamil technical manual on dyeing. What survives are **poems** that describe coloured cloth, flags and canopies in passing, and **inscriptions** that record cloth as gift and as taxable product.\n\n### 1. Pattinappalai\n- **Author and date:** Kadiyalur **Uruttirangannanar**, one of the *Pattuppattu* (Ten Idylls), usually placed in the early centuries CE. It praises **Karikal Chola** and his port **Kaveripoompattinam** (Puhar) at the mouth of the Kaveri.\n- **Flags and banners:** a famous passage lists the **many kinds of flags** over the city: flags on temples, flags raised by scholars who challenge debate, flags on ships at anchor, flags over **toddy shops**, and flags marking merchant houses and goods. The skyline is described as crowded with coloured cloth.\n- **Mansions and canopies:** the poem describes tall mansions, painted halls and festive decoration. Neighbouring Sangam texts (*Nedunalvadai*, *Maduraikkanji*) describe **canopies** (*vitanam*) and painted ceilings over royal beds and halls.\n- **Trade:** Pattinappalai lists goods landing at Puhar: horses by sea, pepper, gems, gold, sandal, pearls and products of many lands. Cloth is part of this flow.\n- **Caution:** the poem does not describe *how* the flags were coloured. It proves demand for **coloured and patterned cloth**, not the kalam-and-mordant method as such.\n\n### 2. Chola Epigraphs on Cloth Gifts\n- Chola inscriptions (9th–13th centuries) at Thanjavur, Kumbakonam, Darasuram and other delta temples record gifts of **cloth for deities** (*tiru-p-parivattam*), **canopies** (*vitanam*) and **screens**, with endowments to renew them.\n- Rajaraja I's inscriptions at the **Thanjavur Brihadishvara** temple list in detail gifts of jewels, vessels and furnishings, giving the model for the temple's material wealth that included cloth furnishings.\n\n### 3. Chola Textile Taxes\n- Inscriptions list many dues (*irai*). Among those tied to cloth:\n  - ***Tari-irai*** – a tax **per loom** (*tari*);\n  - ***Tari-k-kurai*** / ***tari-p-pudavai*** – cloth or cash due from looms;\n  - ***Pattadai-nulayam*** – a due on **yarn and silk cloth** (*nūl*, thread; *paṭṭu*, silk);\n  - dues on **dyers** and on bazaar stalls, along with *chekku-irai* (oil-press tax) in the same lists.\n- Temples often received villages with these dues **assigned to them**, and temple weavers and dyers were sometimes **exempted** in return for supplying cloth.\n- Exact meanings of some terms are debated, and lists differ by region and reign.\n\n### 4. Reading the Two Together\n- The poems show a **coloured-cloth culture** in the Chola country from the early centuries CE. The inscriptions show that by the Chola empire cloth was **organised, taxed and endowed** through temples.\n- The gap between them, how the cloth was actually painted, is filled by later European reports and by the technique itself.\n"
  }
]

EDGES = [
  [
    "technology-kalamkari-iron-acetate-black-mordant-fermentation-and-alum-red-painting",
    "applies_concept",
    "concept-alizarin-chelation-alum-mordanting-and-cotton-cellulose-bonding-chemistry",
    "material_culture",
    "Sangam Era to Late Medieval Era",
    "Alum-painted areas turn red in the chayroot boil because alizarin chelates the fixed Al3+ into an Al-Ca lake, while kasim iron gives violet-black",
    "Cardon (2007)"
  ],
  [
    "technology-kalamkari-iron-acetate-black-mordant-fermentation-and-alum-red-painting",
    "depends_on",
    "concept-kadukkai-myrobalan-pre-treatment-and-tannic-acid-fiber-priming-biochemistry",
    "material_culture",
    "Sangam Era to Late Medieval Era",
    "Kasim black only forms as ferric tannate on cloth already primed with kadukkai tannin in buffalo milk",
    "Beaulieu Manuscript (c. 1734)"
  ],
  [
    "technology-kalamkari-iron-acetate-black-mordant-fermentation-and-alum-red-painting",
    "utilizes_artifact",
    "artifact-tapered-bamboo-kalam-pens-wool-reservoir-tips-and-teak-printing-blocks",
    "material_culture",
    "Early Medieval Era to Late Medieval Era",
    "Kasim and alum are drawn with split-nib bamboo kalams fed by squeezed wool reservoirs, or stamped with teak blocks",
    "Irwin & Hall (1971)"
  ],
  [
    "technology-wax-and-clay-resist-indigo-vat-immersion-and-riverbank-bleaching-technology",
    "produces_artifact",
    "artifact-painted-chintz-temple-hangings-canopies-and-vegetable-dyed-calico-bolts",
    "material_culture",
    "Late Medieval Era",
    "Wax-dammar resist, cold indigo dipping and riverbank bleaching give the blue and green of temple hangings, canopies and export calico",
    "Varadarajan (1982)"
  ],
  [
    "technology-kalamkari-iron-acetate-black-mordant-fermentation-and-alum-red-painting",
    "produces_artifact",
    "artifact-painted-chintz-temple-hangings-canopies-and-vegetable-dyed-calico-bolts",
    "material_culture",
    "Late Medieval Era",
    "Iron-black outlines and alum-chayroot red grounds define the registers of temple hangings and vitanam canopies",
    "Irwin & Hall (1971)"
  ],
  [
    "place-kodali-karuppur-ancient-chola-wax-resist-and-kalamkari-haven",
    "practices_technology",
    "technology-wax-and-clay-resist-indigo-vat-immersion-and-riverbank-bleaching-technology",
    "material_culture",
    "Chola Era to Thanjavur Maratha Era",
    "Kodali Karuppur zari-brocade cloth was wax-resisted and indigo-dipped between woven gold areas and bleached on Kaveri delta sand banks",
    "Calico Museum collection"
  ],
  [
    "concept-sangam-and-medieval-coromandel-chintz-export-trade-and-textile-iconography",
    "trades_artifact",
    "artifact-painted-chintz-temple-hangings-canopies-and-vegetable-dyed-calico-bolts",
    "material_culture",
    "Late Medieval Era",
    "VOC and EIC factories at Pulicat, Nagapattinam and Fort St George bought painted chintz and calico by the corge",
    "Arasaratnam (1986)"
  ],
  [
    "institution-ezhuthup-pudavai-artisan-guilds-and-temple-vastra-painting-patronage",
    "organizes_practice",
    "technology-kalamkari-iron-acetate-black-mordant-fermentation-and-alum-red-painting",
    "material_culture",
    "Chola Era to Late Medieval Era",
    "Hereditary chayakkarar dyers and chitrakarar painters shared kasim pots, indigo vats and bleaching grounds under temple patronage",
    "Ramaswamy (1985)"
  ],
  [
    "institution-ezhuthup-pudavai-artisan-guilds-and-temple-vastra-painting-patronage",
    "patronizes_place",
    "place-kodali-karuppur-ancient-chola-wax-resist-and-kalamkari-haven",
    "material_culture",
    "Chola Era to Thanjavur Maratha Era",
    "Delta temple endowments and the Thanjavur court sustained Kaveri-delta weaving and painting villages such as Kodali Karuppur",
    "Thanjavur District Gazetteer"
  ],
  [
    "text-sangam-pattinappalai-and-chola-epigraphs-on-painted-canopies-and-cloth-taxes",
    "documents",
    "institution-ezhuthup-pudavai-artisan-guilds-and-temple-vastra-painting-patronage",
    "material_culture",
    "Sangam Era to Chola Era",
    "Pattinappalai flags of Puhar and Chola records of vitanam gifts, tari-irai loom tax and pattadai-nulayam document the cloth economy",
    "South Indian Inscriptions"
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
