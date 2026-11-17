#!/usr/bin/env python3
"""
Harvester: Batch 56 Corpus 2 - Ancient Tamil Palm-Leaf Manuscripts, Ezhuthani Stylus Calligraphy & Chuvadi Preservation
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
        "slug": "technology-borassus-flabellifer-frond-curing-ribbon-sizing-and-turmeric-fumigation",
        "file": "technology-borassus-flabellifer-frond-curing-ribbon-sizing-and-turmeric-fumigation.md",
        "category": "technology",
        "name_en": "Borassus Frond Curing, Ribbon Sizing & Turmeric Fumigation Technology",
        "name_ta": "பனை ஓலை பதனிடுதல், பட்டி அளவிடுதல் மற்றும் மஞ்சள் புகையூட்டல் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Writing-substrate preparation craft of the Tamil scribes: selecting tender yet lignified young fan leaves of the Palmyra (Borassus flabellifer) and Talipot (Corypha umbraculifera), slicing out the hard midribs, steeping the leaflets in tank mud and calcium lime brine, boiling them in turmeric (Curcuma longa) rhizome decoction and fumigating them over turmeric smoke to prevent micro-fungal rot, then pressing, polishing and trimming them into uniform long ribbons (Odu / Olai) with twin guide holes punched for the binding cords.",
        "summary_ta": "எழுத்துக்கு ஏற்ற முதிராத ஆனால் உறுதியான இளம் பனை ஓலைகளையும் தாளிப்பனை ஓலைகளையும் தேர்ந்தெடுத்து, நடு நரம்பை நீக்கி, குளச் சேற்றிலும் சுண்ணாம்பு உப்பு நீரிலும் ஊறவைத்து, மஞ்சள் கிழங்குக் கஷாயத்தில் வேகவைத்து மஞ்சள் புகையூட்டிப் பூஞ்சை அழுகலைத் தடுத்து, அழுத்தி மெருகேற்றி, ஒரே அளவான நீண்ட ஓடுகளாக வெட்டிக் கயிறு கோக்க இரண்டு துளைகள் இடும் பாரம்பரிய ஓலைப் பதனத் தொழில்நுட்பம்.",
        "sources": [
            "Tholkappiyam Eluthathikaram (commentarial tradition)",
            "U. V. Swaminatha Iyer, En Charitham",
            "Agrawal, Conservation of Manuscripts and Paintings of South-East Asia"
        ],
        "content": "# Borassus Frond Curing, Ribbon Sizing & Turmeric Fumigation Technology\n\nBefore a single letter could be incised, the Tamil scribe needed a writing substrate that would neither split under the stylus nor rot in the monsoon. The answer was the cured palm leaf (**ஓலை / Olai**, a finished leaf being an **ஓடு / Odu** or **ஏடு / Edu**), prepared from the young fan leaves of the **Palmyra** (*Borassus flabellifer*, பனை) and, for broad premium leaves, the **Talipot** palm (*Corypha umbraculifera*, தாளிப்பனை).\n\n### 1. Frond Selection (*ஓலை தேர்வு*)\n- Only the **tender yet lignified** young fan leaves are cut: unfolded but not yet sun-hardened, pale green, supple enough to bend without cracking yet already lignified enough to hold an incision. Old leaves are brittle; very young spear leaves shrink and wrinkle.\n- Fronds are harvested in the dry months and the leaflets (segments) are separated from the petiole.\n\n### 2. Midrib Slicing & Mud-and-Lime Steeping (*நரம்பு நீக்கல், ஊறல்*)\n- The thick central **midrib** of each leaflet is sliced away with a curved knife, leaving two flat half-ribbons.\n- The ribbons are bundled and steeped for several days in **tank mud** or in **calcium lime brine** (*chunnambu* water with a little salt). The alkaline steep leaches sugars and starches that would feed moulds and insects, softens the cuticle and evens the colour.\n\n### 3. Turmeric Boiling & Fumigation (*மஞ்சள் வேகவைத்தல், புகையூட்டல்*)\n- The leaves are boiled in a decoction of **turmeric** (*Curcuma longa*, மஞ்சள்) rhizome, sometimes with neem leaves. Curcuminoids penetrate the leaf tissue and act as an antifungal and insect-deterrent, preventing **micro-fungal rot** and foxing.\n- After boiling, leaves are hung over smouldering turmeric and herbal smoke (**fumigation**), then dried in shade; direct sun makes them brittle.\n\n### 4. Pressing, Polishing & Ribbon Sizing (*அளவிடுதல்*)\n- Dried leaves are pressed flat under weighted boards, then rubbed smooth with a polished stone, conch shell or cloth.\n- They are stacked and trimmed with a long knife against a wooden template into **uniform long ribbons** of equal length and width, so that every leaf of a bundle aligns.\n- **Twin guide holes** are punched at fixed distances from either end; a long binding cord passes through one hole, a short pin or cord through the other, keeping the leaves in register.\n\n### 5. Results\nA properly cured Palmyra or Talipot leaf takes a sharp, clean incision, resists termites and fungi, and in a dry archive survives three to five centuries before it must be recopied.\n"
    },
    {
        "slug": "technology-ezhuthani-iron-stylus-incising-and-lampblack-ink-inlaying",
        "file": "technology-ezhuthani-iron-stylus-incising-and-lampblack-ink-inlaying.md",
        "category": "technology",
        "name_en": "Ezhuthani Iron-Stylus Incising & Lampblack Ink-Inlaying Technology",
        "name_ta": "இரும்பு எழுத்தாணி எழுத்துக் கீறல் மற்றும் மை-கரி வண்டல் நிரப்புத் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The scribal writing technique of incising rounded Tamil and Vatteluttu letters into cured palm leaves with tempered steel-pointed styluses (Ezhuthani, the heavy Gundezhuthani and the long Vaarezharhuthani) held nearly upright and guided by the left thumbnail so the point never tears the horizontal fibre bundles, followed by inlaying: rubbing charcoal lampblack soot mixed with resinous Dillenia or castor oil across the colourless incisions and wiping the surface clean so that only pitch-black, indelible characters remain in the grooves.",
        "summary_ta": "பதனிட்ட ஓலையில் கடினமாக்கப்பட்ட இரும்பு முனை கொண்ட எழுத்தாணி, குண்டெழுத்தாணி, வாரெழுத்தாணி ஆகியவற்றால் நார் இழைகள் கிழியாமல் இடக்கைக் கட்டைவிரல் நகத்தின் வழிகாட்டலில் வட்ட வடிவத் தமிழ், வட்டெழுத்து எழுத்துகளைக் கீறி, பின் விளக்குக் கரிப் புகையை ஆமணக்கு அல்லது பிசின் எண்ணெயுடன் கலந்து கீறல்களில் தேய்த்து, மேற்பரப்பைத் துடைத்து அழியாத கருமை எழுத்துகளை வெளிப்படுத்தும் தொழில்நுட்பம்.",
        "sources": [
            "Tholkappiyam Eluthathikaram",
            "Naladiyar and Thirukkural commentarial colophons",
            "Government Oriental Manuscripts Library, Chennai: scribal practice notes"
        ],
        "content": "# Ezhuthani Iron-Stylus Incising & Lampblack Ink-Inlaying Technology\n\nTamil palm-leaf writing is not painted but **engraved**. The scribe (*ezhuthukkarar*) cuts the letters into the leaf with an iron stylus, the **எழுத்தாணி / Ezhuthani**, and then makes the invisible grooves legible by inlaying soot. This two-stage technique gave South Indian manuscripts their characteristic crisp, black, rounded script.\n\n### 1. The Stylus Family\n- **Ezhuthani** (எழுத்தாணி): the everyday stylus, a hand-length iron rod with a **tempered steel point**.\n- **Gundezhuthani** (குண்டெழுத்தாணி): a heavier stylus with a bulbous or knobbed head that rests in the palm, for steady, deep strokes.\n- **Vaarezharhuthani** (வாரெழுத்தாணி): a long stylus whose upper end is a trimming blade, used by professional copyists.\n\n### 2. Incising Posture & Fibre Mechanics (*கீறல்*)\n- The leaf rests on the scribe's left hand or a notched holder; the stylus is held almost **upright** in the right hand while the **left thumbnail** (often with a small groove filed into it) guides the point and the leaf is moved, not the hand.\n- The cut must be shallow and even. Cured palm leaf consists of long **horizontal fibre bundles** running along its length; a deep or straight horizontal stroke runs between them and splits the leaf. Scribes therefore wrote in short, rounded strokes and avoided long horizontal lines and dotted pulli marks that might puncture the leaf.\n- An expert could incise continuously without looking at the leaf, producing up to several leaves a day.\n\n### 3. Lampblack Ink-Inlaying (*மை தேய்த்தல்*)\n- Freshly incised letters are nearly colourless. The scribe prepares an inlay of **charcoal lampblack** soot (*kari*, கரி) scraped from oil lamps or burnt plant material, mixed with a resinous oil such as **Dillenia** (Dillenian) seed resin or **castor oil** (*amanakku ennai*), sometimes with crushed leaf juice.\n- The paste is rubbed across the whole leaf with a cloth pad; it sinks into every incision.\n- The surface is then **wiped clean** with a dry cloth or sawdust, leaving the leaf surface pale and the grooves filled with **pitch-black, indelible characters**. Because the pigment sits below the surface, it does not rub off with handling.\n"
    },
    {
        "slug": "artifact-inscribed-chuvadi-palm-leaf-bundles-teak-binding-boards-and-silk-cords",
        "file": "artifact-inscribed-chuvadi-palm-leaf-bundles-teak-binding-boards-and-silk-cords.md",
        "category": "artifact",
        "name_en": "Inscribed Chuvadi Palm-Leaf Bundles, Teak Binding Boards & Silk Cords",
        "name_ta": "எழுதப்பட்ட ஏட்டுச் சுவடிகள், தேக்கு மரக் கட்டைகள் மற்றும் பட்டு நூல்கள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The bound Tamil manuscript object: multi-leaf palm-leaf bundles (Chuvadi) stacked between carved teak or sandalwood wooden cover boards (Kambik-Kattu), threaded with waxed cotton or braided silk cords through the perforated binding holes (Kuzhi) and secured by bone pins, with the cord wound around the boards and knotted to a coin or bead so the leaves stay aligned and protected.",
        "summary_ta": "தேக்கு அல்லது சந்தன மரத்தில் செதுக்கிய மேல் கீழ் மரக் கட்டைகளுக்கு (கம்பிக்கட்டு) இடையே அடுக்கிய பல ஓலைகளைக் கொண்ட ஏட்டுச் சுவடிகள்; ஓலைகளின் குழிகள் வழியே மெழுகு பூசிய பருத்தி அல்லது பின்னிய பட்டு நூல் கோத்து, எலும்பு ஆணிகளால் பூட்டி, கட்டைகளைச் சுற்றிக் கட்டப்பட்ட சுவடிப் பொருள்.",
        "sources": [
            "Tamil Nadu Archives Manuscript Catalogues",
            "Thanjavur Maharaja Serfoji's Saraswathi Mahal Library collections",
            "U. V. Swaminatha Iyer, En Charitham"
        ],
        "content": "# Inscribed Chuvadi Palm-Leaf Bundles, Teak Binding Boards & Silk Cords\n\nA Tamil book was a **சுவடி / Chuvadi**: a stack of inscribed palm leaves held between two wooden boards and tied with a cord. The physical design of the bundle is a preservation technology in itself.\n\n### 1. The Leaf Stack\n- A chuvadi may hold from a dozen to several hundred leaves, each numbered in Tamil numerals on the margin. Large works are split into several bundles.\n- All leaves share the same length and the same pair of perforated binding holes, the **குழி / Kuzhi**.\n\n### 2. Wooden Cover Boards (*கம்பிக்கட்டு / Kambik-Kattu*)\n- The top and bottom of the stack are protected by **carved teak** (*thekku*, தேக்கு) or fragrant **sandalwood** boards cut slightly larger than the leaves. Teak's natural oils and tectoquinones resist termites; sandalwood adds aromatic insect repellence.\n- Prestige manuscripts carry lacquered, painted or carved boards with floral borders, deities, or the name of the donor.\n\n### 3. Cords & Pins (*நூல், ஆணி*)\n- A **waxed cotton** or **braided silk** cord is threaded through one Kuzhi of every leaf and both boards, then wound several times around the bundle.\n- The second hole receives a short **bone pin** (or bamboo or brass pin) that locks the leaves in register so they cannot rotate on the cord and fray at the hole.\n- The free end of the cord is tied to a coin, bead or small wooden toggle (*kili*) for tightening.\n\n### 4. Storage\nBundles were wrapped in red or yellow cloth, the colour of turmeric, and stored on raised wooden shelves or in boxes in temple and matha archives, away from damp floors.\n"
    },
    {
        "slug": "artifact-forged-steel-ezhuthani-stylus-set-knife-edged-cutters-and-rubbing-cloths",
        "file": "artifact-forged-steel-ezhuthani-stylus-set-knife-edged-cutters-and-rubbing-cloths.md",
        "category": "artifact",
        "name_en": "Forged Steel Ezhuthani Stylus Set, Knife-Edged Cutters & Rubbing Cloths",
        "name_ta": "வடிவேல் இரும்பு எழுத்தாணித் தொகுப்பு, வெட்டுக் கத்திகள் மற்றும் மை தேய்ப்புத் துணிகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The artisanal scribe's toolkit: blacksmith-forged dual-function iron styluses with a razor-sharp leaf-trimming knife blade at one end and a micro-burnished, needle-fine stylus point at the other, carried in a cloth or wooden case together with folded flannel rubbing cloths soaked in Dillenia soot and oil for blackening freshly incised leaves.",
        "summary_ta": "கொல்லர் வடித்த இருமுனை இரும்பு எழுத்தாணிகள்: ஒரு முனையில் ஓலை வெட்டும் கூர்மையான கத்தி, மறுமுனையில் மெருகேற்றிய ஊசி முனை; அவற்றுடன் கரிப்புகையும் எண்ணெயும் ஊறிய மை தேய்ப்புத் துணிகள் அடங்கிய எழுத்தாளரின் கருவித் தொகுப்பு.",
        "sources": [
            "Madras Government Museum: scribal implements collection",
            "Thanjavur Saraswathi Mahal Library display collections",
            "Ethnographic surveys of Tamil village blacksmiths (Kollar)"
        ],
        "content": "# Forged Steel Ezhuthani Stylus Set, Knife-Edged Cutters & Rubbing Cloths\n\nEvery Tamil scribe carried a compact, personal kit. Its core was the **dual-function stylus**: one forged iron tool that both cut leaves to size and wrote on them.\n\n### 1. Dual-Function Stylus (*கத்தி-எழுத்தாணி*)\n- Forged by the village blacksmith (*kollar*) from wrought iron, with a **steel-edged tip** quench-hardened for durability.\n- **One end**: a flat, **razor-sharp leaf-trimming blade** (*olai kaththi*) used to cut leaves to length, open bundles, square edges and scrape off errors.\n- **Other end**: a tapering **micro-burnished stylus needle**, polished on a whetstone and leather so that it glides through leaf tissue without catching the fibres.\n- Many sets fold: the blade swings into a slotted handle of horn, brass or wood. Ornate examples carry brass inlay, parrot or yali finials and the owner's name incised along the shaft.\n\n### 2. Knife-Edged Cutters\n- Larger **knife-edged cutters** and straight-edge trimming knives were used with a wooden template to size whole stacks of leaves at once, and a pointed awl or heated iron rod pierced the binding holes.\n\n### 3. Rubbing Cloths (*மை தேய்ப்புத் துணி*)\n- Folded pads of **flannel** or coarse cotton cloth, kept permanently **soaked in Dillenia soot** (lampblack) mixed with oil, were used to rub pigment into fresh incisions; a second clean cloth wiped the surface.\n- The kit was stored in a cloth roll, palm-leaf box or carved wooden case (*ezhuthani petti*).\n"
    },
    {
        "slug": "concept-vatteluttu-and-tamil-rounded-ductus-biomechanics-on-fibrous-substrates",
        "file": "concept-vatteluttu-and-tamil-rounded-ductus-biomechanics-on-fibrous-substrates.md",
        "category": "concept",
        "name_en": "Vatteluttu & Tamil Rounded Ductus Biomechanics on Fibrous Substrates",
        "name_ta": "நார்க் கட்டமைப்பில் வட்டெழுத்து மற்றும் தமிழ் வட்ட வடிவ எழுத்து இயக்கவியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The paleographical explanation of why early Tamil and Vatteluttu orthography evolved circular curves and loops instead of straight horizontal lines: a stylus stroke running parallel to the longitudinal vascular bundles of a palm leaf acts like a wedge that slits and tears the fragile leaf along its grain, so the writing ductus favoured rounded loops, circles and short arcs that cut across fibres, a material constraint that shaped the rounded letterforms of South Indian scripts.",
        "summary_ta": "பனை ஓலையின் நீள்வாக்கு நார் இழைகளுக்கு இணையாக நேர்க்கோடு கீறினால் ஓலை கிழிந்து போகும்; எனவே தொடக்ககாலத் தமிழ், வட்டெழுத்து எழுத்துகள் நேர்கோடுகளைத் தவிர்த்து வட்டங்களும் வளைவுகளும் கொண்டு வளர்ந்தன என்பதை விளக்கும் எழுத்தியல் இயக்கவியல் கோட்பாடு.",
        "sources": [
            "Iravatham Mahadevan, Early Tamil Epigraphy",
            "T. V. Mahalingam, Early South Indian Palaeography",
            "Richard Salomon, Indian Epigraphy"
        ],
        "content": "# Vatteluttu & Tamil Rounded Ductus Biomechanics on Fibrous Substrates\n\n**Ductus** is the sequence, direction and shape of the strokes with which a letter is made. Tamil, **Vatteluttu** (வட்டெழுத்து, \"rounded script\") and the other southern scripts share a strikingly rounded ductus, while the north Indian Brahmi descendants written with ink on birch bark and paper kept straight lines and a horizontal headline. The difference is largely biomechanical.\n\n### 1. The Substrate: Longitudinal Vascular Bundles\n- A palm leaf is a laminate of long, parallel **vascular bundles** and fibre strands running the full length of the leaf, embedded in softer parenchyma.\n- Across the grain the leaf is strong; along the grain it is weak, like wood.\n\n### 2. Why Straight Horizontal Lines Fail\n- Leaves are written along their length, so a **horizontal** stroke runs **parallel** to the fibres.\n- A pointed stylus dragged along this line drops into the soft tissue between two bundles and acts as a wedge: the incision propagates as a **slit**, and a long straight line can **tear** the leaf through.\n- Headlines and long horizontal bars, as in Nagari, were therefore impractical on palm leaf.\n\n### 3. Rounded Loops as a Solution\n- **Circles, loops and arcs** continuously change direction, so most of each stroke crosses the fibres at an angle and the cut cannot run along a single seam.\n- Over centuries this pressure transformed angular Tamil-Brahmi into the curved **Vatteluttu** of the Pandya and Chera country and into rounded modern Tamil, Malayalam and Sinhala shapes.\n- The same constraint explains why scribes often omitted the dot (*pulli*): a dot is a puncture that easily becomes a hole.\n\n### 4. Contrast with Stone\nOn granite, chisel-cut inscriptions could carry straight lines, yet the rounded forms learned on palm leaf were carried over into stone, so epigraphy preserves the ductus of the manuscript hand.\n"
    },
    {
        "slug": "concept-citronella-and-curcuminoid-natural-insect-repellence-and-durability",
        "file": "concept-citronella-and-curcuminoid-natural-insect-repellence-and-durability.md",
        "category": "concept",
        "name_en": "Citronella & Curcuminoid Natural Insect Repellence & Durability",
        "name_ta": "சிட்ரோனெல்லா மற்றும் குர்குமினாய்டு இயற்கை பூச்சி விரட்டும் வேதியியல் மற்றும் நிலைத்தன்மை",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The long-term conservation chemistry of Tamil palm-leaf manuscripts: periodic oiling with essential oils of citronella grass (Cymbopogon nardus), lemon-grass oil and neem seed oil, combined with native turmeric curcuminoid polyphenols, re-plasticizes the dried lignin and cellulose so leaves stay flexible, repels and inhibits silverfish (Lepisma saccharina), termites and bookworm beetles, and allows manuscripts to survive more than 500 years in tropical humidity.",
        "summary_ta": "சிட்ரோனெல்லா புல் எண்ணெய், எலுமிச்சைப் புல் எண்ணெய், வேப்பெண்ணெய் ஆகியவற்றைக் கால இடைவெளியில் ஓலைகளில் பூசுவதும் மஞ்சளின் குர்குமினாய்டு பாலிஃபீனால்களும் உலர்ந்த லிக்னினை மென்மையாக்கி, வெள்ளிமீன் பூச்சி, கறையான் ஆகியவற்றைத் தடுத்து, வெப்ப மண்டல ஈரப்பதத்தில் ஐந்நூறு ஆண்டுகளுக்கு மேல் சுவடிகளைப் பாதுகாக்கும் பாதுகாப்பு வேதியியல்.",
        "sources": [
            "National Mission for Manuscripts, Conservation Guidelines",
            "INTACH Indian Conservation Institute: palm-leaf treatment reports",
            "Siddha Gunapadam: Mooligai Vaguppu"
        ],
        "content": "# Citronella & Curcuminoid Natural Insect Repellence & Durability\n\nA palm leaf is organic tissue in a hot, humid climate full of insects. That Tamil chuvadis survive for **more than 500 years** is the result of a periodic, botanical conservation regime.\n\n### 1. The Threats\n- **Silverfish** (*Lepisma saccharina*) graze the leaf surface and starch residues, erasing letters.\n- **Termites** and **bookworm beetles** (anobiid larvae) tunnel through leaves and wooden boards.\n- Moulds bloom in the monsoon; drying in the hot season makes leaves brittle as the **lignin** and cellulose lose moisture and plasticity.\n\n### 2. Essential-Oil Treatment (*எண்ணெய் பூசுதல்*)\n- Scribes and archivists periodically rubbed leaves with **citronella oil** (*Cymbopogon nardus*), **lemon-grass oil** (*Cymbopogon citratus*) and **neem seed oil** (*Azadirachta indica*, வேப்பெண்ணெய்).\n- Citronellal, geraniol and citral are strong insect repellents; neem's azadirachtin and limonoids act as antifeedants and growth regulators.\n- The oil film also **plasticizes the dried lignin**: oil molecules lubricate the fibre matrix, restoring flexibility so leaves bend instead of cracking, and slow moisture exchange.\n\n### 3. Curcuminoid Polyphenols\n- Turmeric from the curing bath leaves **curcuminoids** (curcumin, demethoxycurcumin) bound in the leaf. These polyphenols are antifungal and antioxidant, inhibiting mould growth and slowing oxidative yellowing.\n- Bundles were also wrapped in turmeric-dyed cloth and stored with dried neem leaves, vasambu (sweet flag) and black pepper.\n\n### 4. Ritual Recurrence\nThe annual **Saraswathi Puja** became the occasion for opening, cleaning, oiling and re-tying manuscripts, building conservation into the religious calendar.\n"
    },
    {
        "slug": "concept-chuvadi-pedagogical-tradition-thinnai-school-rote-recitation-and-scribing",
        "file": "concept-chuvadi-pedagogical-tradition-thinnai-school-rote-recitation-and-scribing.md",
        "category": "concept",
        "name_en": "Chuvadi Pedagogical Tradition, Thinnai-School Rote Recitation & Scribing",
        "name_ta": "சுவடி வழி கல்வி மரபு, திண்ணைப் பள்ளிக்கூட மனன முறை மற்றும் ஏட்டுப் படிப்பு",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The traditional educational epistemology of the Tamil village verandah school (Thinnai Pallikkoodam): under the Vathiyar teacher, children first traced Tamil letters with a finger on sand beds spread on the verandah floor, chanting aloud in unison, before graduating to incising dried palm leaves with iron styluses, memorising ethical texts such as Aathichoodi, Kondraivendhan and Thirukkural, and arithmetic multiplication and fraction tables (Ensuvadi / Ennsuvadi) by rote recitation.",
        "summary_ta": "கிராமத் திண்ணைப் பள்ளிக்கூடத்தில் வாத்தியார் வழிகாட்டலில் குழந்தைகள் முதலில் தரையில் பரப்பிய மணலில் விரலால் எழுத்துகளை எழுதிப் பழகி, பின்னர் உலர்ந்த ஓலைகளில் எழுத்தாணியால் எழுதக் கற்று, ஆத்திசூடி, கொன்றைவேந்தன், திருக்குறள் போன்ற அற நூல்களையும் எண்சுவடி வாய்ப்பாடுகளையும் மனனம் செய்த கல்வி மரபு.",
        "sources": [
            "U. V. Swaminatha Iyer, En Charitham",
            "Dharampal, The Beautiful Tree (Madras Presidency indigenous education survey, 1822-26)",
            "Ensuvadi and Kanakkathikaram arithmetic primers"
        ],
        "content": "# Chuvadi Pedagogical Tradition, Thinnai-School Rote Recitation & Scribing\n\nUntil the late nineteenth century most Tamil children learned to read, write and reckon in the **திண்ணைப் பள்ளிக்கூடம் / Thinnai Pallikkoodam**, a school held on the raised verandah (*thinnai*) of the teacher's or a patron's house.\n\n### 1. The Sand Bed (*மணலில் எழுதுதல்*)\n- Beginners sat cross-legged before a layer of fine **sand** spread on the verandah floor. The teacher (*vathiyar*) or a senior pupil (*sattampillai*, monitor) guided the child's forefinger to **trace Tamil letters** in the sand.\n- Each letter was chanted aloud as it was drawn; the sand was smoothed and the letter written again. Writing, sound and memory were trained together.\n- Initiation often began on Vijayadasami with *aksharabhyasam*, writing the first letters in rice grains.\n\n### 2. Graduating to Palm Leaf and Stylus\n- After mastering the letters in sand, pupils received their own **ezhuthani** and dried palm leaves and learned to **incise** with the stylus, copying model leaves written by the teacher.\n- Older pupils copied whole texts, so each school was also a small scriptorium and a source of new chuvadis.\n\n### 3. Rote Recitation (*மனனம்*)\n- The curriculum was memorised by **choral rote recitation**: *Aathichoodi* and *Kondraivendhan* of Avvaiyar, *Moothurai*, *Nalvazhi*, *Nanneri*, then *Thirukkural* and *Nighandu* lexicons.\n- Arithmetic came from the **Ensuvadi** (எண்சுவடி), palm-leaf tables of multiplication, Tamil fractions (*mukkaal, arai, kaal, maakaani, mundhiri*) and measures, chanted daily until instant.\n\n### 4. Epistemology\nKnowledge was held to live in the voice and memory, with the chuvadi as a reference and a check; the 1822-26 Madras Presidency survey recorded thousands of such schools.\n"
    },
    {
        "slug": "institution-madurai-and-thanjavur-saraswathi-mahal-manuscript-scriptoria-and-chuvadi-libraries",
        "file": "institution-madurai-and-thanjavur-saraswathi-mahal-manuscript-scriptoria-and-chuvadi-libraries.md",
        "category": "institution",
        "name_en": "Madurai & Thanjavur Manuscript Scriptoria, Saraswathi Mahal & Chuvadi Libraries",
        "name_ta": "மதுரை மற்றும் தஞ்சாவூர் சரசுவதி மகால் ஏட்டுச் சுவடி நூலகங்கள் மற்றும் எழுத்துப் பட்டறைகள்",
        "era": "Medieval Era to Modern Era",
        "year_start": 600,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The royal and monastic manuscript institutions of the Tamil country: the Thanjavur Saraswathi Mahal Library of the Nayak and Maratha kings (expanded by Serfoji II), the Madurai scriptoria, and the Saiva matha repositories of Thiruvaduthurai and Dharmapuram Adheenams, which employed hundreds of professional scribes (Ezhuthukkarar) to periodically recopy deteriorating palm-leaf manuscripts onto fresh leaves and so maintain civilisational textual continuity.",
        "summary_ta": "நாயக்கர், மராத்திய மன்னர்களின் தஞ்சாவூர் சரசுவதி மகால் நூலகம், மதுரை எழுத்துப் பட்டறைகள், திருவாவடுதுறை, தருமபுரம் ஆதீன மடங்களின் சுவடிக் களஞ்சியங்கள் ஆகியவை நூற்றுக்கணக்கான எழுத்துக்காரர்களைக் கொண்டு சிதைந்து வரும் ஓலைச் சுவடிகளை மீண்டும் புதிய ஓலைகளில் படியெடுத்து நாகரிகத் தொடர்ச்சியைக் காத்த நிறுவனங்கள்.",
        "sources": [
            "Thanjavur Maharaja Serfoji's Saraswathi Mahal Library catalogues",
            "Thiruvaduthurai and Dharmapuram Adheenam histories",
            "U. V. Swaminatha Iyer, En Charitham"
        ],
        "content": "# Madurai & Thanjavur Manuscript Scriptoria, Saraswathi Mahal & Chuvadi Libraries\n\nA palm leaf lasts a few centuries; Tamil literature has lasted two millennia. The gap was bridged by institutions that systematically **recopied** manuscripts before they decayed.\n\n### 1. Thanjavur Saraswathi Mahal Library (*சரசுவதி மகால் நூலகம்*)\n- Founded as a palace library by the **Thanjavur Nayaks** (16th-17th centuries) and greatly enlarged by the **Maratha** rulers, above all **Serfoji II** (1798-1832).\n- Holds tens of thousands of palm-leaf and paper manuscripts in Tamil, Sanskrit, Marathi and Telugu on literature, medicine, music, astronomy and architecture.\n- Palace scribes copied, collated and catalogued texts; the library survives as one of Asia's oldest functioning libraries.\n\n### 2. Madurai Scriptoria\n- Madurai, seat of the legendary Tamil Sangams and of the Pandya and later Nayak courts, sustained temple and court scriptoria around the Meenakshi temple, and later the Madurai Tamil Sangam (1901) gathered manuscripts.\n\n### 3. Monastic Repositories (*மடங்கள், ஆதீனங்கள்*)\n- Saiva **mathas** such as **Thiruvaduthurai** and **Dharmapuram Adheenams** kept chuvadi libraries of Thevaram, Saiva Siddhanta and grammatical texts and patronised scholars; it was at Thiruvaduthurai that U. V. Swaminatha Iyer studied under Meenakshisundaram Pillai.\n\n### 4. Scribes and Recopying (*எழுத்துக்காரர்*)\n- Professional scribes, the **Ezhuthukkarar**, worked in teams, copying a deteriorating chuvadi onto fresh cured leaves every few generations, collating variant readings and adding colophons with dates and scribe names.\n- This cyclical recopying is why Sangam texts reached the twentieth century, when scholars printed them from surviving chuvadis.\n"
    },
    {
        "slug": "place-tirunelveli-ancient-thamirabarani-olaimchuvadi-manuscript-haven",
        "file": "place-tirunelveli-ancient-thamirabarani-olaimchuvadi-manuscript-haven.md",
        "category": "place",
        "name_en": "Tirunelveli: Ancient Thamirabarani Olaichuvadi Manuscript Haven",
        "name_ta": "திருநெல்வேலி - பண்டைய தாமிரபரணி ஓலைச்சுவடி மற்றும் எழுத்துக் கலைத் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Tirunelveli (lat 8.7139, lng 77.7567), the Thamirabarani river delta capital of the southern Pandya country beside the Nellaiappar temple, renowned as a premier scribal and literary hub where palm-leaf manuscripts of Sangam grammars, Agastya (Agathiyar) treatises of the Pothigai hills, and Saiva Siddhanta canonical texts were copied by hereditary scribal families and preserved in temple archives and village houses.",
        "summary_ta": "தாமிரபரணி ஆற்றுப் படுகையில் நெல்லையப்பர் கோயிலைச் சுற்றி அமைந்த தென் பாண்டிய நாட்டுத் தலைநகர் திருநெல்வேலி; சங்க இலக்கண நூல்கள், பொதிகை மலை அகத்தியர் நூல்கள், சைவ சித்தாந்த நூல்கள் ஆகியவற்றின் ஓலைச்சுவடிகள் கோயில் கருவூலங்களிலும் வீடுகளிலும் படியெடுக்கப்பட்டுப் பாதுகாக்கப்பட்ட எழுத்துக் கலைத் தளம்.",
        "sources": [
            "Tirunelveli District Gazetteer",
            "Nellaiappar Temple inscriptions",
            "Manonmaniam Sundaranar University manuscript survey"
        ],
        "content": "# Tirunelveli: Ancient Thamirabarani Olaichuvadi Manuscript Haven\n\n**Tirunelveli** (திருநெல்வேலி, Nellai; `lat 8.7139, lng 77.7567`) stands on the banks of the **Thamirabarani**, the perennial river that descends from the **Pothigai** (Agasthyamalai) hills, the mountain of the sage **Agastya**.\n\n### 1. Geography\n- The Thamirabarani delta is a rich *marutham* landscape of paddy, plantain and palmyra groves; the dry coastal plain to the east is the heartland of the Palmyra palm that supplied writing leaves.\n- The twin city of Tirunelveli-Palayamkottai grew around the **Nellaiappar-Kanthimathi** temple, a Pandya foundation enlarged over many centuries.\n\n### 2. A Scribal and Literary Hub\n- Temple archives (*kovil karuvoolam*) and the houses of hereditary scribal and scholar families held chuvadis of **Sangam grammars** (Tholkappiyam and its commentaries), **Agastya / Agathiyar** treatises on grammar, medicine and Siddha lore associated with the Pothigai hills, and **Saiva Siddhanta** canonical texts such as Sivagnana Bodham.\n- Nearby **Alwarthirunagari** (birthplace of Nammalvar) and Thiruvaduthurai-linked mathas formed a network of copying centres along the river.\n- In the nineteenth century, manuscript hunters including U. V. Swaminatha Iyer collected palm-leaf copies of Sangam works from Tirunelveli households; the river's legendary *Aadi Perukku* custom of floating old manuscripts also took many leaves.\n\n### 3. Legacy\nTirunelveli remained a centre of Tamil scholarship, with Manonmaniam Sundaranar University continuing manuscript surveys and digitisation in the district.\n"
    },
    {
        "slug": "text-tholkappiyam-and-medieval-commentaries-on-eluthu-script-and-et-chuvadi",
        "file": "text-tholkappiyam-and-medieval-commentaries-on-eluthu-script-and-et-chuvadi.md",
        "category": "text",
        "name_en": "Tholkappiyam & Medieval Commentaries on Eluthu Script & Et-Chuvadi",
        "name_ta": "தொல்காப்பியம் மற்றும் இடைக்கால உரையாசிரியர்கள் கூறும் எழுத்து மற்றும் ஏட்டுச் சுவடி",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1400,
        "thinai": "marutham",
        "summary_en": "The textual tradition on Tamil writing: the grammatical phonetics and graphic dictums of the Tholkappiyam Eluthathikaram (the book on letters), including the description of the dotted pulli and the shape of letters, together with the medieval commentaries of Ilampooranar and Naccinarkkiniyar which discuss the materials of writing, the stylus engraving of letters on leaves, and the copying and preservation of Et-Chuvadi palm-leaf books.",
        "summary_ta": "தொல்காப்பிய எழுத்ததிகாரம் கூறும் எழுத்தொலி இலக்கணமும் புள்ளி, எழுத்து வடிவம் பற்றிய நூற்பாக்களும், இளம்பூரணர், நச்சினார்க்கினியர் ஆகிய இடைக்கால உரையாசிரியர்கள் எழுதுபொருள், எழுத்தாணி கொண்டு ஓலையில் எழுதுதல், ஏட்டுச் சுவடிப் பாதுகாப்பு பற்றிக் கூறும் விளக்கங்களும் அடங்கிய நூல் மரபு.",
        "sources": [
            "Tholkappiyam Eluthathikaram",
            "Ilampooranar Urai",
            "Naccinarkkiniyar Urai"
        ],
        "content": "# Tholkappiyam & Medieval Commentaries on Eluthu Script & Et-Chuvadi\n\n### 1. Tholkappiyam Eluthathikaram (*எழுத்ததிகாரம்*)\n- The **Tholkappiyam**, the oldest surviving Tamil grammar, opens with the **Eluthathikaram**, the book on **eluthu** (எழுத்து, letters / sounds). Its nine chapters (*iyal*) define the thirty primary letters (12 vowels and 18 consonants), the secondary sounds (*sarpu eluthu*) such as aaytham, their places and manner of articulation, their time-measure (*maathirai*), and the rules of sandhi.\n- Several sutras treat letters as **visible shapes**: consonants and the short *e* and *o* are marked with a **pulli** (dot), and the *makaram* is said to be distinguished by its inner dot, evidence that the grammarian wrote for a script culture.\n\n### 2. Ilampooranar (*இளம்பூரணர்*, c. 11th-12th century)\n- The earliest surviving commentator on the whole Tholkappiyam. In explaining the letter sutras he refers to the form of letters as written, and to writing on leaves (*edu*) with the stylus, where a pulli could tear the leaf and was often omitted by scribes.\n\n### 3. Naccinarkkiniyar (*நச்சினார்க்கினியர்*, c. 14th century)\n- The great polymath commentator, who also annotated Pathuppattu, Kalithokai and Jeevaka Chinthamani. His glosses mention the materials of writing, the incising of letters, and the reading and correcting of **Et-Chuvadi** (ஏட்டுச் சுவடி), palm-leaf books, discussing scribal errors that arise in copying.\n\n### 4. Manuscript Transmission\n- Both commentaries survived only because the chuvadis containing them were repeatedly recopied; colophons at the end of manuscripts record the scribe, date and the ritual invocation *Hari Om* or *Sivamayam* written before beginning.\n"
    }
]

EDGES = [
    [
        "technology-borassus-flabellifer-frond-curing-ribbon-sizing-and-turmeric-fumigation",
        "enables",
        "technology-ezhuthani-iron-stylus-incising-and-lampblack-ink-inlaying",
        "material_culture",
        "Sangam Era to Modern Era",
        "Mud-and-lime steeped, turmeric-boiled and sized Odu ribbons provide the supple substrate that takes clean stylus incisions",
        "Craft Observation"
    ],
    [
        "technology-borassus-flabellifer-frond-curing-ribbon-sizing-and-turmeric-fumigation",
        "embodies",
        "concept-citronella-and-curcuminoid-natural-insect-repellence-and-durability",
        "material_culture",
        "Sangam Era to Modern Era",
        "Turmeric boiling and fumigation lay down the curcuminoid polyphenols that protect leaves from fungal rot and insects",
        "Conservation Science"
    ],
    [
        "technology-ezhuthani-iron-stylus-incising-and-lampblack-ink-inlaying",
        "utilizes",
        "artifact-forged-steel-ezhuthani-stylus-set-knife-edged-cutters-and-rubbing-cloths",
        "material_culture",
        "Sangam Era to Modern Era",
        "Incising and lampblack inlaying are performed with the forged dual-function stylus and soot-soaked rubbing cloths",
        "Craft Observation"
    ],
    [
        "technology-ezhuthani-iron-stylus-incising-and-lampblack-ink-inlaying",
        "produces",
        "artifact-inscribed-chuvadi-palm-leaf-bundles-teak-binding-boards-and-silk-cords",
        "material_culture",
        "Sangam Era to Modern Era",
        "Inscribed and blackened leaves are stacked and bound between teak Kambik-Kattu boards into chuvadi bundles",
        "Archival Records"
    ],
    [
        "technology-ezhuthani-iron-stylus-incising-and-lampblack-ink-inlaying",
        "embodies",
        "concept-vatteluttu-and-tamil-rounded-ductus-biomechanics-on-fibrous-substrates",
        "material_culture",
        "Sangam Era to Modern Era",
        "Stylus strokes parallel to leaf fibres tear the leaf, so the incising technique favours the rounded Vatteluttu ductus",
        "Paleographical Analysis"
    ],
    [
        "concept-chuvadi-pedagogical-tradition-thinnai-school-rote-recitation-and-scribing",
        "utilizes",
        "artifact-forged-steel-ezhuthani-stylus-set-knife-edged-cutters-and-rubbing-cloths",
        "material_culture",
        "Sangam Era to Modern Era",
        "Thinnai-school pupils graduated from sand-bed tracing to their own ezhuthani and palm leaves",
        "Ethnographic Accounts"
    ],
    [
        "institution-madurai-and-thanjavur-saraswathi-mahal-manuscript-scriptoria-and-chuvadi-libraries",
        "preserves",
        "artifact-inscribed-chuvadi-palm-leaf-bundles-teak-binding-boards-and-silk-cords",
        "material_culture",
        "Medieval Era to Modern Era",
        "Saraswathi Mahal and matha libraries stored, oiled and periodically recopied chuvadi bundles",
        "Archival Records"
    ],
    [
        "institution-madurai-and-thanjavur-saraswathi-mahal-manuscript-scriptoria-and-chuvadi-libraries",
        "administers",
        "concept-citronella-and-curcuminoid-natural-insect-repellence-and-durability",
        "material_culture",
        "Medieval Era to Modern Era",
        "Library and matha archivists applied citronella, lemon-grass and neem oil treatments to manuscripts",
        "Conservation Records"
    ],
    [
        "institution-madurai-and-thanjavur-saraswathi-mahal-manuscript-scriptoria-and-chuvadi-libraries",
        "operates_in",
        "place-tirunelveli-ancient-thamirabarani-olaimchuvadi-manuscript-haven",
        "material_culture",
        "Medieval Era to Modern Era",
        "The matha and temple copying network extended to the Thamirabarani scribal centres of Tirunelveli",
        "Historical Records"
    ],
    [
        "text-tholkappiyam-and-medieval-commentaries-on-eluthu-script-and-et-chuvadi",
        "documents",
        "concept-vatteluttu-and-tamil-rounded-ductus-biomechanics-on-fibrous-substrates",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Eluthathikaram sutras on letter shape and pulli, and the commentaries on stylus writing, attest the leaf-shaped script",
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
