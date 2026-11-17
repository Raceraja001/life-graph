#!/usr/bin/env python3
"""
Harvester: Batch 59 - Keezhadi Ancient Ivory Lathe-Turning, Relief Carving & Sangam Bone Projectile Technology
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
    "slug": "technology-ancient-tamil-ivory-lathe-turning-relief-carving-and-hatching-technology",
    "file": "technology-ancient-tamil-ivory-lathe-turning-relief-carving-and-hatching-technology.md",
    "category": "technology",
    "name_en": "Ancient Tamil Ivory Lathe-Turning, Relief Carving & Hatching Technology",
    "name_ta": "பண்டைத் தமிழர் யானைத்தந்தக் கடைசல், புடைப்புச் செதுக்கல் மற்றும் குறுக்குக்கோட்டுக் கீறல் தொழில்நுட்பம்",
    "era": "Sangam Era (Early Historic)",
    "year_start": -600,
    "year_end": 300,
    "thinai": "marutham",
    "summary_en": "The Keezhadi ivory workshop chain: tusk billets are sawn along the pulp axis, soaked to soften, then turned on a reciprocating bow-lathe (vil-kadaisal) whose cord wraps the mandrel so the work spins forward and back with each bow stroke while a hand-held iron graver cuts only on the forward half-cycle; turned blanks are then relief-carved by ground-lowering with chisels and scrapers, finished with fine parallel and cross-hatching (kuṟukku-kīṟal) lines 0.3-0.8 mm apart, dot-in-circle compass-drill punching, and burnishing with leaf abrasives and powdered brick.",
    "summary_ta": "கீழடி தந்தப் பட்டறைச் செயல்முறை: தந்தக் கட்டைகளை நரம்புக்குழி அச்சின் வழியே அறுத்து, ஊறவைத்து மென்மையாக்கி, வில்-கடைசல் எந்திரத்தில் கயிறு சுற்றிய அச்சுத்தண்டு முன்னும் பின்னும் சுழல, இரும்பு உளியால் முன்சுழற்சியில் மட்டும் கடைந்து, பின் தரையைத் தாழ்த்தும் புடைப்புச் செதுக்கல், நுண்ணிய இணைக்கோடு மற்றும் குறுக்குக்கோட்டுக் கீறல், புள்ளி-வட்டத் துளையிடல், செங்கல்தூள் மெருகேற்றல் ஆகியன.",
    "sources": [
      "Keezhadi Excavation Reports, Tamil Nadu State Department of Archaeology (2017-2023)",
      "Amarnath Ramakrishna, ASI Keezhadi Excavation Reports (2014-2016)",
      "Rajan, K., Porunthal Excavation Report (2011-2015)",
      "Krzyszkowska, O., Ivory and Related Materials (1990)",
      "MacGregor, A., Bone, Antler, Ivory and Horn (1985)"
    ],
    "content": "---\nslug: technology-ancient-tamil-ivory-lathe-turning-relief-carving-and-hatching-technology\ncategory: technology\nname_en: Ancient Tamil Ivory Lathe-Turning, Relief Carving & Hatching Technology\nname_ta: பண்டைத் தமிழர் யானைத்தந்தக் கடைசல், புடைப்புச் செதுக்கல் மற்றும் குறுக்குக்கோட்டுக் கீறல் தொழில்நுட்பம்\nera: Sangam Era (Early Historic)\nyear_start: -600\nyear_end: 300\nthinai: marutham\nsummary_en: The Keezhadi ivory workshop chain: tusk billets are sawn along the pulp axis, soaked to soften, then turned on a reciprocating bow-lathe (vil-kadaisal) whose cord wraps the mandrel so the work spins forward and back with each bow stroke while a hand-held iron graver cuts only on the forward half-cycle; turned blanks are then relief-carved by ground-lowering with chisels and scrapers, finished with fine parallel and cross-hatching (kuṟukku-kīṟal) lines 0.3-0.8 mm apart, dot-in-circle compass-drill punching, and burnishing with leaf abrasives and powdered brick.\nsummary_ta: கீழடி தந்தப் பட்டறைச் செயல்முறை: தந்தக் கட்டைகளை நரம்புக்குழி அச்சின் வழியே அறுத்து, ஊறவைத்து மென்மையாக்கி, வில்-கடைசல் எந்திரத்தில் கயிறு சுற்றிய அச்சுத்தண்டு முன்னும் பின்னும் சுழல, இரும்பு உளியால் முன்சுழற்சியில் மட்டும் கடைந்து, பின் தரையைத் தாழ்த்தும் புடைப்புச் செதுக்கல், நுண்ணிய இணைக்கோடு மற்றும் குறுக்குக்கோட்டுக் கீறல், புள்ளி-வட்டத் துளையிடல், செங்கல்தூள் மெருகேற்றல் ஆகியன.\nsources:\n  - Keezhadi Excavation Reports, Tamil Nadu State Department of Archaeology (2017-2023)\n  - Amarnath Ramakrishna, ASI Keezhadi Excavation Reports (2014-2016)\n  - Rajan, K., Porunthal Excavation Report (2011-2015)\n  - Krzyszkowska, O., Ivory and Related Materials (1990)\n  - MacGregor, A., Bone, Antler, Ivory and Horn (1985)\n---\n\n# Ancient Tamil Ivory Lathe-Turning, Relief Carving & Hatching Technology\n\nIvory and bone objects form a small but technically important class among the finds of **Keezhadi** (Sivagangai district, Vaigai valley), dated by AMS radiocarbon on associated charcoal to roughly the 6th century BCE through the early centuries CE. Ivory dice, combs, hairpins, ear studs and pendants show three linked techniques: **lathe-turning** for round forms, **relief carving** for combs and plaques, and **fine incised hatching** for surface decoration. Comparable ivory work is reported from **Porunthal** (Palani), **Kodumanal** and **Arikamedu**.\n\n### 1. Raw Material Preparation\n1. **Tusk sectioning:** the tusk is cross-cut with a fine iron saw into drums and then split or sawn lengthwise into billets. The hollow proximal *pulp cavity* zone, which is thin-walled, gives rings and bangles. The solid distal third gives dice, pins and comb blanks.\n2. **Seasoning:** fresh ivory holds about 10–12 % water. Billets are dried slowly in shade over weeks so the collagen matrix does not shrink unevenly and split along the growth lamellae.\n3. **Softening:** craft traditions and experimental work show that soaking in water, sour gruel or acidic plant juices softens the surface for carving. The effect is mainly a slight surface demineralisation of the hydroxyapatite, plus reduced brittleness from rehydrating the collagen.\n\n### 2. The Reciprocating Bow-Lathe (Vil-Kadaisal)\n- **Set-up:** the billet is fixed on a wooden or iron **mandrel** held between two fixed centres (pointed pegs in a low wooden frame). A **bow cord** is wrapped one or two turns around the mandrel.\n- **Kinematics:** the turner pushes the bow forward and back. Each stroke spins the work in one direction and then the other (**reciprocating rotation**). Cutting happens only on the half-cycle in which the surface moves *into* the graver edge. On the return half-cycle the graver is eased back. For a mandrel of radius *r* and a bow stroke length *L*, one stroke gives about *L / (2πr)* revolutions. A 40 cm stroke on a 1 cm mandrel gives about 6 turns per stroke.\n- **Surface speed:** at two strokes per second the surface speed on a 1.5 cm workpiece is about 0.5–1 m/s, which suits a material as soft as ivory (Mohs about 2.5).\n- **Tooling:** iron gravers with a square, round-nosed or V tip, held on a tool rest and steadied with the toes or the second hand. Concentric **grooves and ridges** on dice, pin heads and ear studs are cut as the work turns.\n- **Diagnostic tool marks:** bow-lathe work shows **fine spiral chatter marks**, slight **eccentric facets** where the work was re-centred, and **centre-pit holes** at both ends of pins and spindle-like objects.\n\n### 3. Relief Carving\n- **Ground-lowering:** the design is laid out with a scriber, then the background is cut away with small chisels, gouges and scrapers so the motif stands proud in low relief (about 0.5–2 mm).\n- **Comb work:** teeth are cut with a fine saw from both edges of a double-sided comb, after the central bar has been carved or incised. See the artifact dossier for Keezhadi combs.\n- **Undercutting** is used sparingly. Ivory splits along its growth layers, so deep undercuts were avoided.\n\n### 4. Fine Hatching (Kurukku-Keeral)\n- **Parallel hatching and cross-hatching** with a sharp iron burin or a point fills bands and triangles. Line pitch on well-made pieces is about **0.3–0.8 mm**.\n- Lines follow the cutting direction that keeps the burin from following the **Schreger pattern** (see the concept dossier). The carver rotates the piece so cuts cross the dentine tubule direction at a steady angle.\n- Incised lines are often **filled with black or red pigment** (soot-in-resin, red ochre) to make the pattern read clearly.\n\n### 5. Dot-in-Circle Ornament\n- The **ring-and-dot** (dot-in-circle) mark on Keezhadi dice and plaques is cut with a **centre-bit (compass) drill**: a bit with a central point and a cutting spur at a fixed radius. Spun by a bow-drill, it cuts a perfect circle around a centre pit in a second or two.\n- Concentric double circles use a bit with two spurs. The uniform radii across one die show a single tool was used.\n\n### 6. Finishing\n- **Abrasion and polishing:** with fine sand, powdered brick, abrasive leaves (such as fig leaf), then a soft leather and oil. Some ivories may have been **stained** with plant dyes or lac, a technique noted in other Tamil ivory traditions.\n"
  },
  {
    "slug": "technology-bone-and-antler-arrowhead-point-sawing-abrasion-and-fire-hardening-technology",
    "file": "technology-bone-and-antler-arrowhead-point-sawing-abrasion-and-fire-hardening-technology.md",
    "category": "technology",
    "name_en": "Bone & Antler Arrowhead Point Sawing, Abrasion & Fire-Hardening Technology",
    "name_ta": "எலும்பு மற்றும் கலைமான் கொம்பு அம்புமுனை அறுத்தல், தேய்த்தல் மற்றும் தீயில் கடினமாக்கல் தொழில்நுட்பம்",
    "era": "Iron Age to Sangam Era",
    "year_start": -1000,
    "year_end": 300,
    "thinai": "kurinji",
    "summary_en": "How early historic Tamil craftsmen made bone and antler projectile points: groove-and-splinter extraction from deer and cattle metapodial shafts, longitudinal sawing with iron saws, rough shaping by scraping, then grinding on sandstone abrasion slabs to a lenticular or quadrangular cross-section; the base is either reduced to a tapering tang for insertion into a reed or bamboo shaft or bored to a conical socket, and points are fire-hardened by brief heating in hot ash below about 300 C to dry and slightly stiffen the collagen-apatite composite before oiling.",
    "summary_ta": "எலும்பு, கலைமான் கொம்பு அம்புமுனைகள் செய்முறை: மான், மாடு கால் எலும்புத் தண்டுகளில் பள்ளம்-பிளவு முறையில் சிம்பு எடுத்து, இரும்பு ரம்பத்தால் நீளவாக்கில் அறுத்து, சுரண்டி, மணற்கல் தேய்ப்புப் பலகையில் வில்லை வடிவ அல்லது நாற்கோண வெட்டுமுகத்துடன் தேய்த்து, அடிப்பகுதியைக் கொம்பு கொண்டு மூங்கில் அல்லது நாணல் அம்புத்தண்டில் செருகும் கூர்வாலாக அல்லது கூம்புக் குழியாக அமைத்து, சூடான சாம்பலில் சுருக்கமாகச் சூடாக்கிக் கடினமாக்கி எண்ணெய் பூசுதல்.",
    "sources": [
      "Keezhadi Excavation Reports, Tamil Nadu State Department of Archaeology (2017-2023)",
      "Rao, S.R. / ASI, Indian Archaeology - A Review (Paiyampalli, Adichanallur seasons)",
      "Knecht, H. (ed.), Projectile Technology (1997)",
      "MacGregor, A., Bone, Antler, Ivory and Horn (1985)",
      "Purananuru and Malaipadukadam (bow-and-arrow hunting of the kurinji tracts)"
    ],
    "content": "---\nslug: technology-bone-and-antler-arrowhead-point-sawing-abrasion-and-fire-hardening-technology\ncategory: technology\nname_en: Bone & Antler Arrowhead Point Sawing, Abrasion & Fire-Hardening Technology\nname_ta: எலும்பு மற்றும் கலைமான் கொம்பு அம்புமுனை அறுத்தல், தேய்த்தல் மற்றும் தீயில் கடினமாக்கல் தொழில்நுட்பம்\nera: Iron Age to Sangam Era\nyear_start: -1000\nyear_end: 300\nthinai: kurinji\nsummary_en: How early historic Tamil craftsmen made bone and antler projectile points: groove-and-splinter extraction from deer and cattle metapodial shafts, longitudinal sawing with iron saws, rough shaping by scraping, then grinding on sandstone abrasion slabs to a lenticular or quadrangular cross-section; the base is either reduced to a tapering tang for insertion into a reed or bamboo shaft or bored to a conical socket, and points are fire-hardened by brief heating in hot ash below about 300 C to dry and slightly stiffen the collagen-apatite composite before oiling.\nsummary_ta: எலும்பு, கலைமான் கொம்பு அம்புமுனைகள் செய்முறை: மான், மாடு கால் எலும்புத் தண்டுகளில் பள்ளம்-பிளவு முறையில் சிம்பு எடுத்து, இரும்பு ரம்பத்தால் நீளவாக்கில் அறுத்து, சுரண்டி, மணற்கல் தேய்ப்புப் பலகையில் வில்லை வடிவ அல்லது நாற்கோண வெட்டுமுகத்துடன் தேய்த்து, அடிப்பகுதியைக் கொம்பு கொண்டு மூங்கில் அல்லது நாணல் அம்புத்தண்டில் செருகும் கூர்வாலாக அல்லது கூம்புக் குழியாக அமைத்து, சூடான சாம்பலில் சுருக்கமாகச் சூடாக்கிக் கடினமாக்கி எண்ணெய் பூசுதல்.\nsources:\n  - Keezhadi Excavation Reports, Tamil Nadu State Department of Archaeology (2017-2023)\n  - Rao, S.R. / ASI, Indian Archaeology - A Review (Paiyampalli, Adichanallur seasons)\n  - Knecht, H. (ed.), Projectile Technology (1997)\n  - MacGregor, A., Bone, Antler, Ivory and Horn (1985)\n  - Purananuru and Malaipadukadam (bow-and-arrow hunting of the kurinji tracts)\n---\n\n# Bone & Antler Arrowhead Point Sawing, Abrasion & Fire-Hardening Technology\n\nPolished bone points are common finds at South Indian Iron Age and early historic sites, including **Keezhadi**, **Adichanallur**, **Paiyampalli** and **Kodumanal**. Many are classed as arrowheads; others as awls, styluses or weaving tools. Iron arrowheads were also in use by this time, but bone points stayed in use because they were cheap, light, easy to resharpen and well suited to hunting small and medium game.\n\n### 1. Raw Material\n- **Long bones:** metapodials (cannon bones) and tibiae of **cattle, sambar, chital and blackbuck** give thick, straight cortical walls. Ribs are used for flat points.\n- **Antler:** sambar and chital antler is tougher than bone because it holds more collagen and less mineral. It resists brittle fracture, which suits points that must survive impact.\n\n### 2. Blank Extraction (Groove-and-Splinter and Sawing)\n1. **Groove-and-splinter:** two parallel grooves are cut along the bone shaft with a burin or iron point until they meet the medullary cavity. The strip between them is levered out as a long, straight blank.\n2. **Iron saw cutting:** in the early historic period, blanks are often **sawn** with a thin iron saw, leaving flat, striated saw facets on the sides.\n3. **Epiphysis removal:** joint ends are cut off by a ring groove and snap.\n\n### 3. Shaping by Scraping and Abrasion\n- **Scraping** with iron knives or stone flakes removes the outer surface and makes rough symmetry.\n- **Grinding** on **sandstone or quartzite abrasion slabs**, often with water and sand, gives the final form. Grooved abrader stones with U-shaped channels are used to round shafts and tangs.\n- Typical **cross-sections:** circular, lenticular (lens-shaped), triangular or **quadrangular (diamond)**. Diamond sections give two or four cutting edges that widen the wound channel.\n- Final **polish** comes from fine abrasion with leather and sand. This high gloss is one reason excavators call them *polished bone points*.\n\n### 4. Hafting: Tang versus Socket\n- **Tanged points:** the base is ground to a **tapering tang** and pushed into the hollow end of a **reed or bamboo shaft** (*kanai*). It is bound with sinew or plant fibre and sealed with resin or lac. A slight **shoulder** above the tang stops the point from splitting the shaft on impact.\n- **Socketed points:** the base is bored to a **conical socket** with a bow-drill. The point then slides onto a tapered wooden **foreshaft**. Sockets suit thick antler bases.\n- **Foreshaft systems** let a hunter recover the main shaft while the point and foreshaft stay in the animal.\n\n### 5. Fire-Hardening\n- Points are warmed briefly in **hot ash or beside embers**. Below about **300 °C** this drives off water and slightly stiffens the collagen. Above about 300–400 °C the collagen starts to char, the bone blackens and it becomes **more brittle**, so overheating spoils a point.\n- After heating, points are **rubbed with oil or fat**, which slows re-absorption of moisture and gives a dark sheen.\n- Heated bone can be identified by colour change (cream to brown to black) and by microscopic surface cracking. The extent of deliberate heating on South Indian points still needs systematic study.\n"
  },
  {
    "slug": "concept-elephant-dentine-ivory-schreger-line-crystallography-and-carving-mechanics",
    "file": "concept-elephant-dentine-ivory-schreger-line-crystallography-and-carving-mechanics.md",
    "category": "concept",
    "name_en": "Elephant Dentine Ivory Schreger-Line Crystallography & Carving Mechanics",
    "name_ta": "யானைத்தந்தத் தந்தினி ஷ்ரெகர் கோடுகள் படிகவியலும் செதுக்கல் இயந்திரவியலும்",
    "era": "Timeless (Materials Science)",
    "year_start": -600,
    "year_end": 2026,
    "thinai": "kurinji",
    "summary_en": "The materials science of elephant tusk dentine: a composite of about 60-70 percent carbonated hydroxyapatite nanocrystals on a type-I collagen fibril scaffold, pierced by sinusoidal radiating dentinal tubules whose wave interference shows on cross-sections as the Schreger pattern of intersecting lines; Elephas and Loxodonta ivory has obtuse outer Schreger angles above about 115 degrees, unlike mammoth ivory below 90 degrees, and this checkerboard anisotropy controls splitting along concentric growth lamellae, graver chatter, and the best cutting directions for turning and hatching.",
    "summary_ta": "யானைத்தந்தத் தந்தினியின் பொருளறிவியல்: சுமார் 60-70 விழுக்காடு கார்பனேற்ற ஹைட்ராக்ஸிஅபடைட் நுண்படிகங்கள் வகை-I கொலாஜன் இழைகளின் மேல் அமைந்த கலவைப்பொருள்; அலைவடிவ தந்தினிக் குழாய்கள் குறுக்குவெட்டில் ஷ்ரெகர் கோடுகளாகத் தெரிகின்றன; ஆசிய, ஆப்பிரிக்க யானைத்தந்தத்தின் வெளி ஷ்ரெகர் கோணம் 115 பாகைக்கு மேல்; இந்தத் திசைசார் அமைப்பே வளர்ச்சி அடுக்குகள் வழியே பிளவு, உளி அதிர்வு, கடைசல் மற்றும் கீறலுக்கான சிறந்த வெட்டுத்திசையைத் தீர்மானிக்கிறது.",
    "sources": [
      "Espinoza, E.O. & Mann, M.J., Identification Guide for Ivory and Ivory Substitutes (CITES / WWF, 1991)",
      "Locke, M., Structure of Ivory, Journal of Morphology 269 (2008)",
      "Su, X.W. & Cui, F.Z., Hierarchical structure of ivory, Materials Science and Engineering C 7 (1999)",
      "Krzyszkowska, O., Ivory and Related Materials (1990)"
    ],
    "content": "---\nslug: concept-elephant-dentine-ivory-schreger-line-crystallography-and-carving-mechanics\ncategory: concept\nname_en: Elephant Dentine Ivory Schreger-Line Crystallography & Carving Mechanics\nname_ta: யானைத்தந்தத் தந்தினி ஷ்ரெகர் கோடுகள் படிகவியலும் செதுக்கல் இயந்திரவியலும்\nera: Timeless (Materials Science)\nyear_start: -600\nyear_end: 2026\nthinai: kurinji\nsummary_en: The materials science of elephant tusk dentine: a composite of about 60-70 percent carbonated hydroxyapatite nanocrystals on a type-I collagen fibril scaffold, pierced by sinusoidal radiating dentinal tubules whose wave interference shows on cross-sections as the Schreger pattern of intersecting lines; Elephas and Loxodonta ivory has obtuse outer Schreger angles above about 115 degrees, unlike mammoth ivory below 90 degrees, and this checkerboard anisotropy controls splitting along concentric growth lamellae, graver chatter, and the best cutting directions for turning and hatching.\nsummary_ta: யானைத்தந்தத் தந்தினியின் பொருளறிவியல்: சுமார் 60-70 விழுக்காடு கார்பனேற்ற ஹைட்ராக்ஸிஅபடைட் நுண்படிகங்கள் வகை-I கொலாஜன் இழைகளின் மேல் அமைந்த கலவைப்பொருள்; அலைவடிவ தந்தினிக் குழாய்கள் குறுக்குவெட்டில் ஷ்ரெகர் கோடுகளாகத் தெரிகின்றன; ஆசிய, ஆப்பிரிக்க யானைத்தந்தத்தின் வெளி ஷ்ரெகர் கோணம் 115 பாகைக்கு மேல்; இந்தத் திசைசார் அமைப்பே வளர்ச்சி அடுக்குகள் வழியே பிளவு, உளி அதிர்வு, கடைசல் மற்றும் கீறலுக்கான சிறந்த வெட்டுத்திசையைத் தீர்மானிக்கிறது.\nsources:\n  - Espinoza, E.O. & Mann, M.J., Identification Guide for Ivory and Ivory Substitutes (CITES / WWF, 1991)\n  - Locke, M., Structure of Ivory, Journal of Morphology 269 (2008)\n  - Su, X.W. & Cui, F.Z., Hierarchical structure of ivory, Materials Science and Engineering C 7 (1999)\n  - Krzyszkowska, O., Ivory and Related Materials (1990)\n---\n\n# Elephant Dentine Ivory Schreger-Line Crystallography & Carving Mechanics\n\nIvory is **tusk dentine**: the elephant tusk is an ever-growing upper incisor. Its carving behaviour comes directly from its hierarchical structure, from nanometre-scale crystals up to the visible Schreger pattern.\n\n### 1. Composition\n| Component | Approx. share by weight | Role |\n|---|---|---|\n| Carbonated hydroxyapatite (dahllite), Ca10(PO4)6(OH)2 with CO3 substitution | 60–70 % | Stiffness, hardness |\n| Type-I collagen and non-collagenous proteins | 20–25 % | Toughness, crack deflection |\n| Water | 10–12 % (fresh) | Plasticity; loss causes shrinkage cracks |\n\n- Apatite platelets are tiny (a few nanometres thick, tens of nanometres long) and lie **along collagen fibrils**, like the mineral in bone.\n- **Hardness** is about Mohs 2.25–2.75. This is soft enough to cut with iron and even with hard stone, and hard enough to hold very fine detail.\n- **Density** is about 1.7–1.9 g/cm³.\n\n### 2. Dentinal Tubules and the Schreger Pattern\n- Dentine is pierced by millions of **dentinal tubules**, about 1–3 µm across, that run from the pulp cavity out toward the surface.\n- In elephantids the tubules do not run straight. They follow **sinusoidal (wavy) paths**, and neighbouring tubule bundles are in phase. Seen on a cross-section, the light and dark bands of tubules cut at different angles form two sets of curving lines spiralling clockwise and anticlockwise: the **Schreger lines**, which make the characteristic **checkerboard or engine-turned pattern**.\n- **Schreger angles:** the angles where the two sets intersect are measured near the outer cementum (*outer angles*) and near the pulp (*inner angles*). **Asian (Elephas) and African (Loxodonta) elephant ivory have obtuse outer angles, mostly above about 115°.** **Mammoth ivory has acute outer angles, mostly below 90°.** This is the standard test used in wildlife forensics.\n- Walrus, hippo, sperm whale and warthog teeth lack this pattern. Bone shows **Haversian canals** and lacunae instead. So the Schreger pattern lets an archaeologist tell elephant ivory from bone or other teeth with a hand lens on a broken or cut surface.\n\n### 3. Growth Lamellae\n- Dentine is laid down in **concentric cone-in-cone layers**. Under drying stress or impact, ivory **splits along these lamellae**, giving the familiar delaminated look of weathered archaeological ivory.\n- Burial in acid soils dissolves the apatite, and the collagen decays, so excavated ivory is often fragile and flaky. Keezhadi's ivory survives mostly in consolidated fragments.\n\n### 4. Carving Mechanics\n- **Anisotropy:** ivory is stiffer and splits more easily along the tusk axis than across it. A graver cutting along the axis tends to **run along the lamellae**. Cutting across the tubules gives a cleaner chip.\n- **Chatter:** the checkerboard Schreger pattern means a cutting edge meets alternating zones of tubule direction. On the lathe this can cause fine **periodic chatter marks**. A sharp, low rake angle and light cuts reduce it.\n- **Moisture:** slightly moist ivory cuts more smoothly and chips less. Very dry ivory is brittle.\n- **Heat:** friction heat from fast abrasion can scorch the collagen and cause surface checking. Carvers keep the work cool with water.\n- **Polishability:** because the apatite crystals are so fine and the collagen fills the space between them, ivory takes a **deep, warm, translucent polish** that bone cannot match.\n"
  },
  {
    "slug": "concept-sangam-hunting-ecology-elephant-tusk-gathering-and-forest-tribal-trade",
    "file": "concept-sangam-hunting-ecology-elephant-tusk-gathering-and-forest-tribal-trade.md",
    "category": "concept",
    "name_en": "Sangam Hunting Ecology, Elephant Tusk Gathering & Forest Tribal Trade",
    "name_ta": "சங்ககால வேட்டைச் சூழலியல், யானைத்தந்தச் சேகரிப்பு மற்றும் கானவர் வனப் பண்டமாற்று",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "kurinji",
    "summary_en": "How ivory moved from the kurinji hills to the plains: Kaanavar and Kuravar hill tribes of the Western Ghats and Eastern Ghats collected tusks from naturally dead elephants, elephants killed in pit-traps and kills by tigers, and bartered them along with honey, pepper, sandal and millet at foothill exchange points for paddy, salt, toddy and cloth from the marutham plains; chieftains (velir) asserted first claim over wild tusks as tribute, so the hill-to-plain barter chain fed royal treasuries and urban ivory workshops such as Keezhadi.",
    "summary_ta": "குறிஞ்சி மலையிலிருந்து சமவெளிக்குத் தந்தம் வந்த வழி: மேற்கு, கிழக்கு மலைத்தொடர்களின் கானவர், குறவர் இயற்கையாக இறந்த யானைகள், குழிப்பொறி யானைகள், புலி கொன்ற யானைகளிலிருந்து தந்தங்களைச் சேகரித்துத் தேன், மிளகு, சந்தனம், தினையுடன் அடிவாரச் சந்திகளில் மருதநில நெல், உப்பு, கள், ஆடைக்குப் பண்டமாற்றம் செய்தனர்; வேளிர் தலைவர்கள் காட்டுத் தந்தங்களைத் திறையாக முதலுரிமை கோரினர்.",
    "sources": [
      "Akananooru (kurinji poems on hill-tribe life and elephants)",
      "Malaipadukadam (Perunkunrur Perunkausikanar)",
      "Purananuru (gifts of tusks to bards; tusks in chieftains' halls)",
      "Sukumar, R., The Asian Elephant: Ecology and Management (1989)",
      "Champakalakshmi, R., Trade, Ideology and Urbanization (1996)"
    ],
    "content": "---\nslug: concept-sangam-hunting-ecology-elephant-tusk-gathering-and-forest-tribal-trade\ncategory: concept\nname_en: Sangam Hunting Ecology, Elephant Tusk Gathering & Forest Tribal Trade\nname_ta: சங்ககால வேட்டைச் சூழலியல், யானைத்தந்தச் சேகரிப்பு மற்றும் கானவர் வனப் பண்டமாற்று\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: kurinji\nsummary_en: How ivory moved from the kurinji hills to the plains: Kaanavar and Kuravar hill tribes of the Western Ghats and Eastern Ghats collected tusks from naturally dead elephants, elephants killed in pit-traps and kills by tigers, and bartered them along with honey, pepper, sandal and millet at foothill exchange points for paddy, salt, toddy and cloth from the marutham plains; chieftains (velir) asserted first claim over wild tusks as tribute, so the hill-to-plain barter chain fed royal treasuries and urban ivory workshops such as Keezhadi.\nsummary_ta: குறிஞ்சி மலையிலிருந்து சமவெளிக்குத் தந்தம் வந்த வழி: மேற்கு, கிழக்கு மலைத்தொடர்களின் கானவர், குறவர் இயற்கையாக இறந்த யானைகள், குழிப்பொறி யானைகள், புலி கொன்ற யானைகளிலிருந்து தந்தங்களைச் சேகரித்துத் தேன், மிளகு, சந்தனம், தினையுடன் அடிவாரச் சந்திகளில் மருதநில நெல், உப்பு, கள், ஆடைக்குப் பண்டமாற்றம் செய்தனர்; வேளிர் தலைவர்கள் காட்டுத் தந்தங்களைத் திறையாக முதலுரிமை கோரினர்.\nsources:\n  - Akananooru (kurinji poems on hill-tribe life and elephants)\n  - Malaipadukadam (Perunkunrur Perunkausikanar)\n  - Purananuru (gifts of tusks to bards; tusks in chieftains' halls)\n  - Sukumar, R., The Asian Elephant: Ecology and Management (1989)\n  - Champakalakshmi, R., Trade, Ideology and Urbanization (1996)\n---\n\n# Sangam Hunting Ecology, Elephant Tusk Gathering & Forest Tribal Trade\n\nIvory for workshops such as **Keezhadi** came from wild elephants in the forests of the **Western Ghats** (Anamalai, Palani, Nilgiri) and the hill ranges of the south-east. Sangam poetry describes the **kurinji** (hill) landscape as the home of elephants, hunters and hill tribes, and describes exchange between hill and plain.\n\n### 1. The Hill Peoples\n- **Kaanavar** (கானவர், 'forest people') and **Kuravar** (குறவர்) are the hill folk of Sangam kurinji poetry. They hunt, gather honey, guard millet fields against elephants and boar, and dig pits for game.\n- **Vedar / Eyinar** hunters appear in the *paalai* (dry) tract. Pastoral **Aayar** live on the forest edge (*mullai*).\n\n### 2. Sources of Tusks\n1. **Natural death:** elephants die of age, disease and drought. Tusks survive long after the carcass is gone. Collecting these tusks needed only knowledge of the forest.\n2. **Pit-traps (*kuzhi*):** pits dug on elephant paths and covered with brushwood appear in Sangam poetry, mainly to capture elephants for the king's army, but trapped animals sometimes died.\n3. **Predator kills:** poems repeatedly describe **tigers** attacking elephants. Fights between bull elephants also cause deaths.\n4. **Hunting:** killing a tusker with arrows, spears and poisoned weapons was dangerous and less common than gathering. Male Asian elephants carry tusks, while most females carry only small tushes, so the supply was limited.\n\n### 3. Hill-to-Plain Barter\n- Sangam poems describe hill people bringing down **honey, roots, pepper, sandalwood, millet and tusks** and taking back **paddy, salt, toddy, fish and cloth**. This matches the *thinai* model, in which each landscape exchanges its produce with the others.\n- Exchange took place at **foothill villages and fairs**, and through **itinerant traders** and the bards who travelled between hill chiefs and plains courts.\n- The value of a tusk depended on size and soundness. Large solid tusks went to royal workshops. Fragments, tips and hollow bases went to bangle and bead makers.\n\n### 4. Chieftain Monopoly over Wild Tusks\n- The **Velir** hill chieftains, such as **Pari** of Parambu and **Nannan** of the Ezhil-malai hills, ruled the kurinji tracts. Purananuru and other anthologies describe tusks given as gifts and stored in their halls.\n- A chief's **first claim on tusks** found in his territory, taken as tribute, turned a scattered forest product into concentrated wealth that could be gifted to bards, sent to the Chera, Chola and Pandya courts, or traded. Later inscriptions and practice across India show the king's right over wild elephants and their tusks, so this pattern is plausible for the Sangam period, though the poetry does not describe it as formal law.\n- This political control explains why worked ivory turns up mainly in **urban, elite and workshop contexts** (Keezhadi, Kodumanal, Porunthal, Arikamedu) rather than in ordinary village sites.\n\n### 5. Ecological Limits\n- An elephant population can supply only a small number of naturally shed or dead-animal tusks each year. Sukumar's ecological work suggests that natural mortality in a population of a few thousand would yield at most tens to low hundreds of tusks a year.\n- Demand from war-elephant capture (which needed live animals) and ivory demand (which needed dead ones) pulled in different directions, which is another reason rulers controlled both.\n"
  },
  {
    "slug": "concept-bone-point-fracture-mechanics-composite-projectile-design-and-microwear",
    "file": "concept-bone-point-fracture-mechanics-composite-projectile-design-and-microwear.md",
    "category": "concept",
    "name_en": "Bone Point Fracture Mechanics, Composite Projectile Design & Microwear",
    "name_ta": "எலும்பு அம்புமுனை முறிவு இயந்திரவியல், கூட்டு எறிபடை வடிவமைப்பு மற்றும் நுண்தேய்மானப் பகுப்பாய்வு",
    "era": "Timeless (Materials Science and Archaeometry)",
    "year_start": -1000,
    "year_end": 2026,
    "thinai": "kurinji",
    "summary_en": "Why bone and antler points work and how they fail: cortical bone's collagen-apatite composite has a fracture toughness of roughly 2-7 MPa root-metre, far above flint's below 2, so points bend and crack rather than shatter; composite arrows of reed shaft, foreshaft, sinew binding and resin distribute impact through the haft, and diagnostic impact fractures (spin-off, step-terminating bending fractures, tip crushing, longitudinal splitting from the tang) plus microwear polish and striations seen under SEM separate hunting projectiles from awls, styluses and weaving tools.",
    "summary_ta": "எலும்பு, கொம்பு அம்புமுனைகள் எவ்வாறு செயல்படுகின்றன, எவ்வாறு முறிகின்றன: கொலாஜன்-அபடைட் கலவையான எலும்பின் முறிவு உறுதி கல்லைவிட அதிகம்; நாணல் தண்டு, முன்தண்டு, நரம்புக் கட்டு, பிசின் கொண்ட கூட்டு அம்பு தாக்க ஆற்றலைப் பரப்புகிறது; முனை நசுக்கம், வளைவு முறிவு, கூர்வாலிலிருந்து நீளவாட்டப் பிளவு, நுண்தேய்மான மெருகு, கீறல்கள் ஆகியவை வேட்டை அம்புமுனைகளை எழுத்தாணி, ஊசி, நெசவுக் கருவிகளிலிருந்து பிரித்தறிய உதவுகின்றன.",
    "sources": [
      "Knecht, H. (ed.), Projectile Technology (1997)",
      "Currey, J.D., Bones: Structure and Mechanics (2002)",
      "Arndt, S. & Newcomer, M., Breakage patterns on prehistoric bone points (1986)",
      "Legrand, A. & Sidéra, I., Methods, means and results when studying European bone industries (2007)",
      "Pétillon, J.-M. et al., Hard core and cutting edge: experimental manufacture and use of Magdalenian composite projectile tips (2011)"
    ],
    "content": "---\nslug: concept-bone-point-fracture-mechanics-composite-projectile-design-and-microwear\ncategory: concept\nname_en: Bone Point Fracture Mechanics, Composite Projectile Design & Microwear\nname_ta: எலும்பு அம்புமுனை முறிவு இயந்திரவியல், கூட்டு எறிபடை வடிவமைப்பு மற்றும் நுண்தேய்மானப் பகுப்பாய்வு\nera: Timeless (Materials Science and Archaeometry)\nyear_start: -1000\nyear_end: 2026\nthinai: kurinji\nsummary_en: Why bone and antler points work and how they fail: cortical bone's collagen-apatite composite has a fracture toughness of roughly 2-7 MPa root-metre, far above flint's below 2, so points bend and crack rather than shatter; composite arrows of reed shaft, foreshaft, sinew binding and resin distribute impact through the haft, and diagnostic impact fractures (spin-off, step-terminating bending fractures, tip crushing, longitudinal splitting from the tang) plus microwear polish and striations seen under SEM separate hunting projectiles from awls, styluses and weaving tools.\nsummary_ta: எலும்பு, கொம்பு அம்புமுனைகள் எவ்வாறு செயல்படுகின்றன, எவ்வாறு முறிகின்றன: கொலாஜன்-அபடைட் கலவையான எலும்பின் முறிவு உறுதி கல்லைவிட அதிகம்; நாணல் தண்டு, முன்தண்டு, நரம்புக் கட்டு, பிசின் கொண்ட கூட்டு அம்பு தாக்க ஆற்றலைப் பரப்புகிறது; முனை நசுக்கம், வளைவு முறிவு, கூர்வாலிலிருந்து நீளவாட்டப் பிளவு, நுண்தேய்மான மெருகு, கீறல்கள் ஆகியவை வேட்டை அம்புமுனைகளை எழுத்தாணி, ஊசி, நெசவுக் கருவிகளிலிருந்து பிரித்தறிய உதவுகின்றன.\nsources:\n  - Knecht, H. (ed.), Projectile Technology (1997)\n  - Currey, J.D., Bones: Structure and Mechanics (2002)\n  - Arndt, S. & Newcomer, M., Breakage patterns on prehistoric bone points (1986)\n  - Legrand, A. & Sidéra, I., Methods, means and results when studying European bone industries (2007)\n  - Pétillon, J.-M. et al., Hard core and cutting edge: experimental manufacture and use of Magdalenian composite projectile tips (2011)\n---\n\n# Bone Point Fracture Mechanics, Composite Projectile Design & Microwear\n\nBone and antler points are **composite materials inside a composite weapon**. Their mechanics explain both why they stayed in use alongside iron arrowheads and how archaeologists recognise them.\n\n### 1. Material Mechanics\n| Property | Cortical bone | Antler | Flint | Wrought iron |\n|---|---|---|---|---|\n| Young's modulus (GPa) | 15–20 | 7–10 | ~70 | ~200 |\n| Fracture toughness K_IC (MPa·m^0.5) | ~2–7 | ~4–10 (wet) | ~1–2 | >50 |\n| Work of fracture | moderate | high | low | very high |\n\n- Collagen fibrils bridge cracks and **deflect them along lamellar and osteon boundaries**. A bone point that hits bone often **bends, crushes or splits lengthwise** rather than shattering into pieces like flint.\n- **Antler** has less mineral and more collagen, so it is tougher but less stiff. That is why antler is preferred for points that must survive repeated impacts.\n- **Moisture matters:** dry bone is stiffer but more brittle. Hunters oiled points, which slowed drying.\n\n### 2. Composite Projectile Design\n- **Elements:** point, (optional) **foreshaft**, main shaft (reed or bamboo), **binding** (sinew, which shrinks tight as it dries), **adhesive** (lac or tree resin, sometimes with charcoal or ochre filler), fletching and nock.\n- **Impact load path:** on impact, the point decelerates abruptly. Compressive force passes through the tang into the shaft. The binding stops the shaft end from splitting, and the shoulder of the point transfers load to the shaft end.\n- **Penetration:** a narrow, smooth, polished point with a diamond section slips through skin and muscle with less drag than a rough one. The tip cross-sectional area (TCSA) and the perimeter (TCSP) predict penetration depth.\n- **Mass and balance:** bone points weigh only a few grams. This keeps the front of the arrow light compared with iron points and suits light reed shafts and short-range hunting of birds, hare and small deer.\n- **Detachable designs:** a socketed point on a foreshaft can stay in the wound while the main shaft falls free and is reused.\n\n### 3. Diagnostic Impact Fractures\n- **Tip crushing and flattening** from striking bone.\n- **Bending fractures** with a step or hinge termination across the shaft.\n- **Spin-off fractures**: secondary flake removals from a broken face, typical of axial impact.\n- **Longitudinal splitting** starting from the tang, caused by the shaft driving into the point base.\n- **Burin-like tip fractures** splitting the point at an angle.\n\n### 4. Microwear and Manufacturing Traces\n- Under a stereomicroscope and **SEM**, manufacture leaves **parallel striations** from grinding on sandstone, flat saw facets and scraping chatter.\n- **Use-wear:** projectiles show impact damage near the tip, with little rounding. **Awls and needles** show **rounded, highly polished tips** with circular striations from rotation. **Styluses** show smooth polish on the tip and a bevelled end. **Weaving tools (beaters, pin-beaters)** show transverse polish across the shaft from thread friction.\n- **Hafting traces:** resin residue, binding-wear bands and a sharp change in polish at the edge of the haft show where a point sat in a shaft.\n- These criteria let the bone points of **Keezhadi, Adichanallur and Kodumanal** be sorted into hunting weapons, writing tools and textile tools instead of being lumped together as 'points'.\n"
  },
  {
    "slug": "artifact-keezhadi-carved-ivory-dice-combs-hairpins-and-ear-ornaments",
    "file": "artifact-keezhadi-carved-ivory-dice-combs-hairpins-and-ear-ornaments.md",
    "category": "artifact",
    "name_en": "Keezhadi Carved Ivory Dice, Combs, Hairpins & Ear Ornaments",
    "name_ta": "கீழடி செதுக்கிய தந்தப் பகடைகள், சீப்புகள், கொண்டை ஊசிகள் மற்றும் காதணிகள்",
    "era": "Sangam Era (Early Historic)",
    "year_start": -600,
    "year_end": 300,
    "thinai": "marutham",
    "summary_en": "The ivory finds from the Keezhadi excavations: cubical and oblong ivory dice (pakadai) marked with incised dot-in-circle concentric ring numerals, double-sided ivory combs (seeppu) with coarse and fine tooth rows and a decorated central bar carrying cross-hatched panels and incised motifs, lathe-turned ivory hairpins and kohl rods with knobbed and grooved heads, and ivory ear studs and ear spools turned with concentric grooves, found in habitation layers with gaming pieces, terracotta and Tamil-Brahmi graffiti.",
    "summary_ta": "கீழடி அகழாய்வுத் தந்தப் பொருட்கள்: புள்ளி-வட்ட எண் குறியீடுகள் கீறிய கனசதுர, நீள்சதுரத் தந்தப் பகடைகள்; பருமன், நுண் பற்களுடன் குறுக்குக்கோட்டுக் கீறல் நடுப்பட்டையுடைய இருபக்கத் தந்தச் சீப்புகள்; குமிழ் தலையுடைய கடைசல் கொண்டை ஊசிகளும் மை தீட்டும் கோல்களும்; வட்டப் பள்ளங்கள் கடைந்த தந்தக் காதணிகளும் காதுத் தோடுகளும்.",
    "sources": [
      "Keezhadi: An Urban Settlement of Sangam Age on the Banks of River Vaigai, Tamil Nadu State Department of Archaeology (2019)",
      "Amarnath Ramakrishna, ASI Keezhadi Excavation Reports (2014-2016)",
      "Tamil Nadu State Department of Archaeology, Keezhadi Phase 4-9 reports",
      "Rajan, K., Porunthal Excavation Report"
    ],
    "content": "---\nslug: artifact-keezhadi-carved-ivory-dice-combs-hairpins-and-ear-ornaments\ncategory: artifact\nname_en: Keezhadi Carved Ivory Dice, Combs, Hairpins & Ear Ornaments\nname_ta: கீழடி செதுக்கிய தந்தப் பகடைகள், சீப்புகள், கொண்டை ஊசிகள் மற்றும் காதணிகள்\nera: Sangam Era (Early Historic)\nyear_start: -600\nyear_end: 300\nthinai: marutham\nsummary_en: The ivory finds from the Keezhadi excavations: cubical and oblong ivory dice (pakadai) marked with incised dot-in-circle concentric ring numerals, double-sided ivory combs (seeppu) with coarse and fine tooth rows and a decorated central bar carrying cross-hatched panels and incised motifs, lathe-turned ivory hairpins and kohl rods with knobbed and grooved heads, and ivory ear studs and ear spools turned with concentric grooves, found in habitation layers with gaming pieces, terracotta and Tamil-Brahmi graffiti.\nsummary_ta: கீழடி அகழாய்வுத் தந்தப் பொருட்கள்: புள்ளி-வட்ட எண் குறியீடுகள் கீறிய கனசதுர, நீள்சதுரத் தந்தப் பகடைகள்; பருமன், நுண் பற்களுடன் குறுக்குக்கோட்டுக் கீறல் நடுப்பட்டையுடைய இருபக்கத் தந்தச் சீப்புகள்; குமிழ் தலையுடைய கடைசல் கொண்டை ஊசிகளும் மை தீட்டும் கோல்களும்; வட்டப் பள்ளங்கள் கடைந்த தந்தக் காதணிகளும் காதுத் தோடுகளும்.\nsources:\n  - Keezhadi: An Urban Settlement of Sangam Age on the Banks of River Vaigai, Tamil Nadu State Department of Archaeology (2019)\n  - Amarnath Ramakrishna, ASI Keezhadi Excavation Reports (2014-2016)\n  - Tamil Nadu State Department of Archaeology, Keezhadi Phase 4-9 reports\n  - Rajan, K., Porunthal Excavation Report\n---\n\n# Keezhadi Carved Ivory Dice, Combs, Hairpins & Ear Ornaments\n\nAmong the thousands of finds from **Keezhadi** are ivory objects that show a settled, urban taste for personal ornament and games. They were found in the brick-structure habitation layers, together with black-and-red ware, Tamil-Brahmi inscribed sherds, terracotta gamesmen, spindle whorls and beads.\n\n### 1. Ivory Dice (Pakadai)\n- **Forms:** cubical dice and **oblong (long) dice**. Oblong four-sided dice, which are thrown and land on one of four long faces, are typical of early historic South Asia.\n- **Numbering:** faces carry **incised dot-in-circle (ring-and-dot) marks**, sometimes with **double concentric circles**, made with a centre-bit drill. The count of rings gives the value.\n- **Manufacture:** sawn from solid ivory, faces trued by abrasion, edges slightly rounded. The uniform circle diameters on one die point to a single drill bit.\n- **Context:** dice appear with terracotta gamesmen and hopscotch discs, showing that gaming (the *kavar* and *suthu* of Sangam and Tirukkural) was part of town life. Similar ivory dice are reported from Porunthal.\n\n### 2. Double-Sided Ivory Combs (Seeppu)\n- **Form:** a rectangular plaque with **teeth on both long edges**, one row coarse and one fine. The fine row was used for removing lice and nits, the coarse row for detangling.\n- **Central bar decoration:** the solid band between the two tooth rows is **cross-hatched**, bordered with incised lines, and sometimes decorated with **dot-in-circle motifs or simple figural and geometric motifs**.\n- **Tooth cutting:** teeth were cut with a thin iron saw after the bar was finished. Tooth pitch on the fine side can be under 1 mm.\n- Fragments are common, since fine teeth snap easily.\n\n### 3. Hairpins and Kohl Rods\n- **Lathe-turned shafts** of ivory and bone with **knobbed, bulbous or grooved heads**. Some have finials with several concentric ridges cut on the bow-lathe.\n- **Kohl rods (*mai-kol*)** are short, with a rounded or slightly thickened tip for applying collyrium.\n- **Centre pits** at the ends of some pins show they were held between lathe centres.\n\n### 4. Ear Ornaments\n- **Ear studs and ear spools:** short cylinders or reel-shaped spools turned with **concentric grooves** on the face, worn in stretched earlobes. Sangam poetry often mentions stretched ears and heavy ear ornaments (*kuzhai*, *thodu*).\n- Some studs carry a ring-and-dot face. Others were probably inlaid with gold foil or coloured paste.\n\n### 5. Significance\n- Ivory dice, combs and ornaments are evidence of a **specialist ivory craft** in a Pandya-region town, drawing tusks from the hills (see the hunting-ecology dossier) and serving a literate urban population.\n- The decoration repertoire (dot-in-circle, hatching, concentric grooves) is shared with contemporary bone objects and with the ivory of Porunthal and Kodumanal.\n"
  },
  {
    "slug": "artifact-polished-bone-arrowheads-styluses-needles-and-antler-hafted-tools",
    "file": "artifact-polished-bone-arrowheads-styluses-needles-and-antler-hafted-tools.md",
    "category": "artifact",
    "name_en": "Polished Bone Arrowheads, Styluses, Needles & Antler-Hafted Tools",
    "name_ta": "மெருகேற்றிய எலும்பு அம்புமுனைகள், எழுத்தாணிகள், ஊசிகள் மற்றும் கலைமான் கொம்புப் பிடிக் கருவிகள்",
    "era": "Iron Age to Sangam Era",
    "year_start": -1000,
    "year_end": 300,
    "thinai": "marutham",
    "summary_en": "The bone and antler toolkit of Keezhadi and related early historic sites: highly polished bone arrowheads with tapering tangs or bored sockets and lenticular or diamond cross-sections, double-pointed bone styluses (ezhuthaani-type) for incising palm leaf or wax, eyed bone needles and awls for sewing and leatherwork, weaving pin-beaters, and antler tines and burr sections used as handles and sockets for iron blades, chisels and gravers.",
    "summary_ta": "கீழடி மற்றும் தொடர்புடைய தொல்லியல் தளங்களின் எலும்பு, கொம்புக் கருவிகள்: கூர்வால் அல்லது குழியுடைய, வில்லை அல்லது வைர வெட்டுமுகம் கொண்ட மெருகேற்றிய எலும்பு அம்புமுனைகள்; பனையோலையில் எழுத இருமுனை எலும்பு எழுத்தாணிகள்; துளையுடைய எலும்பு ஊசிகள், தோல் வேலைக்குத் துளைக்கோல்கள்; நெசவுக் கருவிகள்; இரும்பு அலகுகள், உளிகளுக்குப் பிடியாகக் கலைமான் கொம்புகள்.",
    "sources": [
      "Keezhadi Excavation Reports, Tamil Nadu State Department of Archaeology (2017-2023)",
      "Indian Archaeology - A Review (Adichanallur, Paiyampalli, Kodumanal seasons)",
      "Rajan, K., Kodumanal Excavations: A Report (1994 onwards)",
      "MacGregor, A., Bone, Antler, Ivory and Horn (1985)"
    ],
    "content": "---\nslug: artifact-polished-bone-arrowheads-styluses-needles-and-antler-hafted-tools\ncategory: artifact\nname_en: Polished Bone Arrowheads, Styluses, Needles & Antler-Hafted Tools\nname_ta: மெருகேற்றிய எலும்பு அம்புமுனைகள், எழுத்தாணிகள், ஊசிகள் மற்றும் கலைமான் கொம்புப் பிடிக் கருவிகள்\nera: Iron Age to Sangam Era\nyear_start: -1000\nyear_end: 300\nthinai: marutham\nsummary_en: The bone and antler toolkit of Keezhadi and related early historic sites: highly polished bone arrowheads with tapering tangs or bored sockets and lenticular or diamond cross-sections, double-pointed bone styluses (ezhuthaani-type) for incising palm leaf or wax, eyed bone needles and awls for sewing and leatherwork, weaving pin-beaters, and antler tines and burr sections used as handles and sockets for iron blades, chisels and gravers.\nsummary_ta: கீழடி மற்றும் தொடர்புடைய தொல்லியல் தளங்களின் எலும்பு, கொம்புக் கருவிகள்: கூர்வால் அல்லது குழியுடைய, வில்லை அல்லது வைர வெட்டுமுகம் கொண்ட மெருகேற்றிய எலும்பு அம்புமுனைகள்; பனையோலையில் எழுத இருமுனை எலும்பு எழுத்தாணிகள்; துளையுடைய எலும்பு ஊசிகள், தோல் வேலைக்குத் துளைக்கோல்கள்; நெசவுக் கருவிகள்; இரும்பு அலகுகள், உளிகளுக்குப் பிடியாகக் கலைமான் கொம்புகள்.\nsources:\n  - Keezhadi Excavation Reports, Tamil Nadu State Department of Archaeology (2017-2023)\n  - Indian Archaeology - A Review (Adichanallur, Paiyampalli, Kodumanal seasons)\n  - Rajan, K., Kodumanal Excavations: A Report (1994 onwards)\n  - MacGregor, A., Bone, Antler, Ivory and Horn (1985)\n---\n\n# Polished Bone Arrowheads, Styluses, Needles & Antler-Hafted Tools\n\n**Bone points** are among the most frequent worked organic finds at Keezhadi and at South Indian Iron Age and early historic sites. Excavation reports often list them together as 'bone points', but form, section and wear separate several tool types.\n\n### 1. Bone Arrowheads\n- **Length:** about 4–12 cm. **Section:** circular, lenticular, triangular or **diamond (quadrangular)**.\n- **Base:** a **tapering tang**, sometimes with a slight shoulder, for insertion into a reed shaft, or a **bored conical socket** for mounting on a foreshaft.\n- **Surface:** a **high, glossy polish** from fine abrasion and handling, often darkened by heating and oiling.\n- **Damage:** tip crushing, snapped tips and split tangs consistent with impact (see the fracture mechanics dossier).\n\n### 2. Bone Styluses\n- **Double-pointed or point-and-spatula** rods, finely polished, 8–15 cm long. One end is sharp for incising, and the flattened or rounded other end may have smoothed or erased marks.\n- Keezhadi has yielded many **Tamil-Brahmi graffiti** on pottery, showing widespread literacy. Iron styluses (*ezhuthaani*) are best known for writing on palm leaf, but bone styluses are a plausible cheaper alternative and may also have been used for marking pottery before firing.\n- Distinguished from arrowheads by **long, slender, symmetrical** form, absence of tangs, and wear concentrated on the very tip.\n\n### 3. Needles and Awls\n- **Eyed needles** with a drilled or gouged eye, for sewing cloth and stitching mats.\n- **Awls** made from split metapodials, often keeping part of the joint end as a handle, for piercing leather and palm leaf.\n- Wear: rounded tips with **circular striations** from twisting.\n\n### 4. Weaving Tools\n- **Pin-beaters** and flat bone **beaters** used to push weft threads into place. Keezhadi's many spindle whorls and evidence of dyeing vats place them in a textile economy. Wear runs across the tool, not along it.\n\n### 5. Antler-Hafted Tools\n- **Antler tines and burr (base) sections** of sambar and chital are hollowed or bored to make **handles and sockets** for small iron knives, chisels, gravers and awls.\n- Antler's toughness absorbs hammer blows, which made it a preferred handle for the chisels and gravers used to carve ivory and bone.\n- Some antler pieces show **sawn and snapped** ends and **groove-and-splinter** scars, which shows that antler was also worked as raw material on site.\n\n### 6. Significance\nThe bone and antler assemblage shows a craft economy in which the **same workshops and tools** served hunting (arrowheads), literacy (styluses), clothing (needles, awls, beaters) and the ivory craft itself (antler handles for gravers).\n"
  },
  {
    "slug": "place-keezhadi-ancient-pandya-ivory-and-bone-craft-haven",
    "file": "place-keezhadi-ancient-pandya-ivory-and-bone-craft-haven.md",
    "category": "place",
    "name_en": "Keezhadi: Ancient Pandya Ivory & Bone Craft Haven",
    "name_ta": "கீழடி: பண்டைப் பாண்டிய நாட்டுத் தந்தம் மற்றும் எலும்புக் கைவினை மையம்",
    "era": "Sangam Era (Early Historic)",
    "year_start": -600,
    "year_end": 300,
    "thinai": "marutham",
    "summary_en": "Keezhadi (Pallichandai Thidal, Sivagangai district) on the Vaigai about 12 km south-east of Madurai as a centre of ivory and bone craft in the early Pandya country: AMS radiocarbon dates reaching the 6th century BCE, brick buildings, ring-wells and drains, Tamil-Brahmi graffiti, and among the craft debris ivory dice, combs, hairpins and ear studs, polished bone points and styluses, and antler offcuts, with tusks drawn from the Varusanadu, Palani and Western Ghats hills and links to Porunthal, Kodumanal and Madurai.",
    "summary_ta": "மதுரைக்குத் தென்கிழக்கே சுமார் 12 கி.மீ. தொலைவில் வைகைக் கரையில், சிவகங்கை மாவட்டம் பள்ளிச்சந்தைத் திடலில் உள்ள கீழடி, கி.மு. 6ஆம் நூற்றாண்டு வரை செல்லும் கரிமக் காலக்கணிப்பு, செங்கல் கட்டடங்கள், உறைக்கிணறுகள், தமிழ்-பிராமி கீறல்களுடன், தந்தப் பகடைகள், சீப்புகள், கொண்டை ஊசிகள், காதணிகள், எலும்பு அம்புமுனைகள், எழுத்தாணிகள், கொம்புத் துண்டுகள் கிடைத்த பாண்டிய நாட்டுத் தந்த, எலும்புக் கைவினை மையம்.",
    "sources": [
      "Keezhadi: An Urban Settlement of Sangam Age on the Banks of River Vaigai, TNSDA (2019)",
      "Amarnath Ramakrishna, ASI Keezhadi Excavation Reports (2014-2016)",
      "Beta Analytic AMS radiocarbon results for Keezhadi, published by TNSDA (2019)",
      "Rajan, K., Porunthal and Kodumanal Excavation Reports"
    ],
    "content": "---\nslug: place-keezhadi-ancient-pandya-ivory-and-bone-craft-haven\ncategory: place\nname_en: Keezhadi: Ancient Pandya Ivory & Bone Craft Haven\nname_ta: கீழடி: பண்டைப் பாண்டிய நாட்டுத் தந்தம் மற்றும் எலும்புக் கைவினை மையம்\nera: Sangam Era (Early Historic)\nyear_start: -600\nyear_end: 300\nthinai: marutham\nsummary_en: Keezhadi (Pallichandai Thidal, Sivagangai district) on the Vaigai about 12 km south-east of Madurai as a centre of ivory and bone craft in the early Pandya country: AMS radiocarbon dates reaching the 6th century BCE, brick buildings, ring-wells and drains, Tamil-Brahmi graffiti, and among the craft debris ivory dice, combs, hairpins and ear studs, polished bone points and styluses, and antler offcuts, with tusks drawn from the Varusanadu, Palani and Western Ghats hills and links to Porunthal, Kodumanal and Madurai.\nsummary_ta: மதுரைக்குத் தென்கிழக்கே சுமார் 12 கி.மீ. தொலைவில் வைகைக் கரையில், சிவகங்கை மாவட்டம் பள்ளிச்சந்தைத் திடலில் உள்ள கீழடி, கி.மு. 6ஆம் நூற்றாண்டு வரை செல்லும் கரிமக் காலக்கணிப்பு, செங்கல் கட்டடங்கள், உறைக்கிணறுகள், தமிழ்-பிராமி கீறல்களுடன், தந்தப் பகடைகள், சீப்புகள், கொண்டை ஊசிகள், காதணிகள், எலும்பு அம்புமுனைகள், எழுத்தாணிகள், கொம்புத் துண்டுகள் கிடைத்த பாண்டிய நாட்டுத் தந்த, எலும்புக் கைவினை மையம்.\nsources:\n  - Keezhadi: An Urban Settlement of Sangam Age on the Banks of River Vaigai, TNSDA (2019)\n  - Amarnath Ramakrishna, ASI Keezhadi Excavation Reports (2014-2016)\n  - Beta Analytic AMS radiocarbon results for Keezhadi, published by TNSDA (2019)\n  - Rajan, K., Porunthal and Kodumanal Excavation Reports\n---\n\n# Keezhadi: Ancient Pandya Ivory & Bone Craft Haven\n\n**Keezhadi** (கீழடி) lies in Sivagangai district on the south bank of the **Vaigai**, about 12 km south-east of **Madurai**, the Pandya capital. The excavated mound at **Pallichandai Thidal** has been dug by the Archaeological Survey of India (2014–2017) and by the Tamil Nadu State Department of Archaeology (2017 onward), with neighbouring sites at **Konthagai** (burials), **Agaram** and **Manalur**.\n\n### 1. Chronology\n- AMS radiocarbon dates on charcoal published in 2019 place the lower deposits as early as the **6th century BCE**, with occupation through the early centuries CE. These dates are central to debates on the early urbanisation and literacy of the Tamil country.\n\n### 2. Urban Setting\n- **Brick walls and floors**, **terracotta ring-wells** and soak-pits, **brick drains** and **grooved roof tiles** show a planned town.\n- Thousands of **Tamil-Brahmi inscribed sherds** show writing in daily use.\n- Craft evidence includes **dyeing vats** and spindle whorls (textiles), **crucibles** (metal and glass), beads of carnelian, agate and glass, and gold ornaments.\n\n### 3. Ivory and Bone Craft Evidence\n- **Ivory dice**, including oblong and cubical dice with **dot-in-circle** numbering.\n- **Ivory combs**, double-sided, with **cross-hatched** central bars.\n- **Ivory hairpins and ear studs**, lathe-turned with concentric grooves.\n- **Polished bone points** (arrowheads, styluses, awls) in large numbers.\n- **Antler and bone offcuts**, some with saw marks, pointing to on-site working.\n- Animal bone remains from the site include cattle, buffalo, sheep and goat, pig, and deer species such as sambar and chital, which supplied bone and antler.\n\n### 4. Supply Network\n- **Ivory** came from the hills: the **Varusanadu and Andipatti** hills to the west, the **Palani Hills** (where Porunthal has ivory and gem working) and the **Western Ghats**. It probably reached Keezhadi through hill-to-plain barter and chieftains' tribute (see the hunting-ecology dossier).\n- **Porunthal** (Palani) has ivory dice and gem-working evidence. **Kodumanal** (Noyyal valley) was a gem and iron centre. **Madurai** was the political capital and main consumer.\n\n### 5. A Craft Haven\n- Keezhadi fits the picture of a **Sangam-age craft town**: ivory, bone, beads, textiles, pottery and metalwork made side by side for a literate urban population and for trade along the Vaigai to the coast at **Alagankulam** and **Korkai**.\n"
  },
  {
    "slug": "institution-sangam-ivory-craft-guilds-and-chieftain-hunting-patronage-councils",
    "file": "institution-sangam-ivory-craft-guilds-and-chieftain-hunting-patronage-councils.md",
    "category": "institution",
    "name_en": "Sangam Ivory Craft Guilds & Chieftain Hunting Patronage Councils",
    "name_ta": "சங்ககாலத் தந்தக் கைவினைக் குழுக்களும் தலைவர்களின் வேட்டை ஆதரவு அவைகளும்",
    "era": "Sangam Era to Early Medieval Era",
    "year_start": -300,
    "year_end": 900,
    "thinai": "marutham",
    "summary_en": "The social organisation of ivory working and hunting: hereditary ivory carvers (koottu-vinaiyar, later kanni-thanda-vinaignar) working in urban craft streets under royal or merchant patronage, the Velir chieftain court that assigned forest hunting rights, received wild tusks as tribute, organised collective hunts (vettai) with Kaanavar and Vedar hunters and rewarded bards, and later medieval guild charters and temple endowments recording ivory and tusk artisans, as reconstructed from Sangam poetry, Silappatikaram's craft streets and inscriptions.",
    "summary_ta": "தந்தக் கைவினை, வேட்டை ஆகியவற்றின் சமூக அமைப்பு: அரச அல்லது வணிக ஆதரவில் நகரக் கைவினைத் தெருக்களில் பணிபுரிந்த பரம்பரைத் தந்தச் சிற்பிகள்; காட்டு வேட்டை உரிமைகளை வழங்கி, காட்டுத் தந்தங்களைத் திறையாகப் பெற்று, கானவர், வேடருடன் கூட்டு வேட்டை நடத்தி, புலவர்களுக்குப் பரிசளித்த வேளிர் அவை; பிற்காலக் கல்வெட்டுகளில் தந்தக் கலைஞர்களின் குறிப்புகள்.",
    "sources": [
      "Silappatikaram, Indira Vizha Oorettu Kathai (craft streets of Puhar)",
      "Maduraikkanchi (craft quarters and markets of Madurai)",
      "Purananuru (Velir chieftains, gifts of tusks and elephants)",
      "Champakalakshmi, R., Trade, Ideology and Urbanization (1996)",
      "Karashima, N., South Indian History and Society: Studies from Inscriptions (1984)"
    ],
    "content": "---\nslug: institution-sangam-ivory-craft-guilds-and-chieftain-hunting-patronage-councils\ncategory: institution\nname_en: Sangam Ivory Craft Guilds & Chieftain Hunting Patronage Councils\nname_ta: சங்ககாலத் தந்தக் கைவினைக் குழுக்களும் தலைவர்களின் வேட்டை ஆதரவு அவைகளும்\nera: Sangam Era to Early Medieval Era\nyear_start: -300\nyear_end: 900\nthinai: marutham\nsummary_en: The social organisation of ivory working and hunting: hereditary ivory carvers (koottu-vinaiyar, later kanni-thanda-vinaignar) working in urban craft streets under royal or merchant patronage, the Velir chieftain court that assigned forest hunting rights, received wild tusks as tribute, organised collective hunts (vettai) with Kaanavar and Vedar hunters and rewarded bards, and later medieval guild charters and temple endowments recording ivory and tusk artisans, as reconstructed from Sangam poetry, Silappatikaram's craft streets and inscriptions.\nsummary_ta: தந்தக் கைவினை, வேட்டை ஆகியவற்றின் சமூக அமைப்பு: அரச அல்லது வணிக ஆதரவில் நகரக் கைவினைத் தெருக்களில் பணிபுரிந்த பரம்பரைத் தந்தச் சிற்பிகள்; காட்டு வேட்டை உரிமைகளை வழங்கி, காட்டுத் தந்தங்களைத் திறையாகப் பெற்று, கானவர், வேடருடன் கூட்டு வேட்டை நடத்தி, புலவர்களுக்குப் பரிசளித்த வேளிர் அவை; பிற்காலக் கல்வெட்டுகளில் தந்தக் கலைஞர்களின் குறிப்புகள்.\nsources:\n  - Silappatikaram, Indira Vizha Oorettu Kathai (craft streets of Puhar)\n  - Maduraikkanchi (craft quarters and markets of Madurai)\n  - Purananuru (Velir chieftains, gifts of tusks and elephants)\n  - Champakalakshmi, R., Trade, Ideology and Urbanization (1996)\n  - Karashima, N., South Indian History and Society: Studies from Inscriptions (1984)\n---\n\n# Sangam Ivory Craft Guilds & Chieftain Hunting Patronage Councils\n\nThe ivory objects of Keezhadi assume an organised supply of tusks and a skilled class of carvers. No Sangam text describes an 'ivory guild' in so many words, but poetry, epic and inscriptions together let us reconstruct how craft and hunting were organised. Terms below that are reconstructions are marked as such.\n\n### 1. Ivory Carvers in the Craft Streets\n- **Silappatikaram** describes the streets of **Puhar** where different crafts worked side by side, including workers in **ivory**, coral, gold, gems, copper and textiles. **Maduraikkanchi** describes the markets and artisan quarters of Madurai.\n- Crafts were **hereditary and street-based**: a craft family worked, lived and trained apprentices in one quarter. This is the core of a guild-like body even without formal charters.\n- **Patrons:** the royal palace (ivory thrones, couches and inlay; see Nedunalvadai), temples, and rich merchants (combs, dice, ornaments).\n\n### 2. The Chieftain's Hunting Council (Reconstruction)\n- The **Velir** chiefs and the three crowned kings held the forests. Poems describe the **royal hunt (*vettai*)** as a ceremonial and political event, with hunters, dogs and beaters.\n- The chief's court:\n  1. **assigned hunting and gathering rights** to Kaanavar and Kuravar groups in particular hills;\n  2. **received forest produce as tribute**: honey, pepper, sandal and tusks;\n  3. **organised collective hunts**, and elephant capture for the army;\n  4. **redistributed wealth** to bards and dependants. Purananuru repeatedly praises chiefs who gave elephants and other gifts to poets.\n- This was not a formal council with written rules. It was a court of the chief, his kin, his hunt-leaders and his bards. 'Council' here means that gathering.\n\n### 3. Tusk Control as Political Economy\n- By claiming tusks, the chief turned ivory into a **prestige good**. It moved by gift and tribute to the crowned kings and by sale to urban workshops. This explains the concentration of worked ivory in towns like Keezhadi, Kodumanal and Porunthal.\n\n### 4. Medieval Continuity\n- Chola-period and later inscriptions record many **artisan groups** with tax obligations and temple duties. Ivory work for temple chariots, palanquins, caskets and inlay continued into the medieval and Nayaka periods, and the **Travancore** ivory carvers of later centuries are the best documented heirs of the tradition.\n- Later royal practice in South India treated **wild elephants and their tusks as royal property**, which agrees with the Sangam pattern of chieftain claims.\n"
  },
  {
    "slug": "text-sangam-akananooru-and-malaipadukadam-descriptions-of-ivory-and-hunting",
    "file": "text-sangam-akananooru-and-malaipadukadam-descriptions-of-ivory-and-hunting.md",
    "category": "text",
    "name_en": "Sangam Akananooru & Malaipadukadam Descriptions of Ivory & Hunting",
    "name_ta": "சங்க அகநானூறு, மலைபடுகடாம் நூல்களில் யானைத்தந்தமும் வேட்டையும் பற்றிய வருணனைகள்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "kurinji",
    "summary_en": "How Sangam poetry pictures ivory and the hunt: the Akananooru kurinji love poems with tuskers raiding millet fields, Kaanavar watchmen on raised platforms (paran) slinging stones and shouting, tigers fighting elephants, and hill folk using tusks as household objects; and the Malaipadukadam of Perunkunrur Perunkausikanar, a guide-poem (aatruppadai) leading bards to the hill chief Nannan of Pal Kunrakkottam, describing elephants caught in pits, hunters with bows, the hill folk's bartered produce and the gifts awaiting the bard, read alongside Keezhadi's ivory finds.",
    "summary_ta": "சங்கக் கவிதைகளில் தந்தமும் வேட்டையும்: தினைப்புனத்தில் புகும் களிறுகள், பரண் மேல் கவண் எறியும் கானவர் காவலர், புலி-யானைப் போர், தந்தத்தை வீட்டுப் பொருளாகப் பயன்படுத்தும் மலைமக்கள் பற்றிய அகநானூற்றுக் குறிஞ்சிப் பாடல்கள்; பெருங்குன்றூர்ப் பெருங்கௌசிகனார் இயற்றிய மலைபடுகடாம் என்ற கூத்தராற்றுப்படை, நன்னன் சேய் நன்னனிடம் கூத்தரை வழிநடத்தும்போது குழியில் பட்ட யானைகள், வில் வேடர், மலைப் பண்டங்கள், பரிசுகள் ஆகியவற்றை வருணிக்கிறது.",
    "sources": [
      "Akananooru (kurinji poems), ed. U.V. Swaminatha Iyer / N.M. Venkatasamy Nattar",
      "Malaipadukadam (Pattuppattu), Perunkunrur Perunkausikanar",
      "Chelliah, J.V., Pattupattu: Ten Tamil Idylls (1946)",
      "Hart, G.L., The Poems of Ancient Tamil (1975)",
      "Zvelebil, K., The Smile of Murugan (1973)"
    ],
    "content": "---\nslug: text-sangam-akananooru-and-malaipadukadam-descriptions-of-ivory-and-hunting\ncategory: text\nname_en: Sangam Akananooru & Malaipadukadam Descriptions of Ivory & Hunting\nname_ta: சங்க அகநானூறு, மலைபடுகடாம் நூல்களில் யானைத்தந்தமும் வேட்டையும் பற்றிய வருணனைகள்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: kurinji\nsummary_en: How Sangam poetry pictures ivory and the hunt: the Akananooru kurinji love poems with tuskers raiding millet fields, Kaanavar watchmen on raised platforms (paran) slinging stones and shouting, tigers fighting elephants, and hill folk using tusks as household objects; and the Malaipadukadam of Perunkunrur Perunkausikanar, a guide-poem (aatruppadai) leading bards to the hill chief Nannan of Pal Kunrakkottam, describing elephants caught in pits, hunters with bows, the hill folk's bartered produce and the gifts awaiting the bard, read alongside Keezhadi's ivory finds.\nsummary_ta: சங்கக் கவிதைகளில் தந்தமும் வேட்டையும்: தினைப்புனத்தில் புகும் களிறுகள், பரண் மேல் கவண் எறியும் கானவர் காவலர், புலி-யானைப் போர், தந்தத்தை வீட்டுப் பொருளாகப் பயன்படுத்தும் மலைமக்கள் பற்றிய அகநானூற்றுக் குறிஞ்சிப் பாடல்கள்; பெருங்குன்றூர்ப் பெருங்கௌசிகனார் இயற்றிய மலைபடுகடாம் என்ற கூத்தராற்றுப்படை, நன்னன் சேய் நன்னனிடம் கூத்தரை வழிநடத்தும்போது குழியில் பட்ட யானைகள், வில் வேடர், மலைப் பண்டங்கள், பரிசுகள் ஆகியவற்றை வருணிக்கிறது.\nsources:\n  - Akananooru (kurinji poems), ed. U.V. Swaminatha Iyer / N.M. Venkatasamy Nattar\n  - Malaipadukadam (Pattuppattu), Perunkunrur Perunkausikanar\n  - Chelliah, J.V., Pattupattu: Ten Tamil Idylls (1946)\n  - Hart, G.L., The Poems of Ancient Tamil (1975)\n  - Zvelebil, K., The Smile of Murugan (1973)\n---\n\n# Sangam Akananooru & Malaipadukadam Descriptions of Ivory & Hunting\n\nSangam poetry does not describe ivory workshops. It does describe, again and again, the **elephants, hunters and hill people** who were the start of the ivory supply chain. Read alongside the Keezhadi finds, these poems show where tusks came from and how hill and plain related. Specific verse numbers are deliberately not cited here unless they can be checked against a critical edition.\n\n### 1. Akananooru: Kurinji Scenes\n**Akananooru** (அகநானூறு), 400 love poems, places many *kurinji* (union) poems in the hills. Recurring images include:\n- **Tuskers raiding millet (*thinai*) fields** at night, and the girl of the hills guarding the field from a raised **platform (*paran*)**, using a sling (*kavan*) and shouts to drive away elephants and parrots.\n- **Kaanavar** hunters and watchmen, with bows and dogs, tracking game and digging pits.\n- **Tiger and elephant** fights, sometimes ending in the death of the elephant. This is a natural source of tusks.\n- Hill homes where **tusks** appear as everyday objects, for example used as pestles or posts. Poets use this image to show the wealth and wildness of the hills.\n- The hero crossing **dangerous forest paths** at night, among elephants and tigers, to meet the heroine.\n\n### 2. Malaipadukadam: The Guide-Poem to Nannan\n**Malaipadukadam** (மலைபடுகடாம்), also called **Koottaraatruppadai**, is one of the **Ten Idylls (Pattuppattu)**, composed by **Perunkunrur Perunkausikanar**. In 583 lines it guides a troupe of performers (*koothar*) to the hill chief **Nannan son of Nannan** of **Pal Kunrakkottam** (near Navirai hill / the Jawadhu region).\n- The title refers to the **sounds of the mountain**, including elephants' trumpeting, which the poet lists.\n- The road passes through **millet fields, honey cliffs and hunting grounds**. The poem describes **elephants caught in pits**, bow-armed hunters and hill dwellers.\n- It describes the **hospitality of the hill people**, who share food and produce with travelling bards, and the **gifts** the chief will give, a picture of the gift economy that moved forest wealth.\n- It catalogues **hill produce**, the goods that hill people traded to the plains.\n\n### 3. What the Texts Tell the Archaeologist\n| Poetic theme | Archaeological counterpart |\n|---|---|\n| Hill people, hunting, pit-traps | Supply of tusks, bone and antler |\n| Hill-to-plain exchange of produce | Ivory reaching Keezhadi, Porunthal, Kodumanal |\n| Chiefs' gifts to bards | Ivory as a prestige good concentrated in towns |\n| Bows and hunters | Bone and iron arrowheads at Keezhadi and Adichanallur |\n\n### 4. Cautions\n- The poems are literature, not inventories. They follow the *thinai* conventions, in which certain images belong to certain landscapes. They tell us what poets thought typical of the hills, not exact quantities or prices.\n- Palace ivory (thrones, beds) is described more directly in **Nedunalvadai** and court poetry. Hunting ecology belongs to Akananooru, Kurunthokai and Malaipadukadam.\n"
  }
]

EDGES = [
  [
    "technology-ancient-tamil-ivory-lathe-turning-relief-carving-and-hatching-technology",
    "applies_concept",
    "concept-elephant-dentine-ivory-schreger-line-crystallography-and-carving-mechanics",
    "material_culture",
    "Sangam Era",
    "Bow-lathe turning and hatching directions are chosen to suit the Schreger anisotropy and growth lamellae of elephant dentine",
    "Espinoza & Mann (1991)"
  ],
  [
    "technology-ancient-tamil-ivory-lathe-turning-relief-carving-and-hatching-technology",
    "produces_artifact",
    "artifact-keezhadi-carved-ivory-dice-combs-hairpins-and-ear-ornaments",
    "material_culture",
    "Sangam Era",
    "Lathe-turning, relief carving, hatching and centre-bit drilling yield Keezhadi ivory dice, combs, hairpins and ear studs",
    "Keezhadi Excavation Reports"
  ],
  [
    "technology-ancient-tamil-ivory-lathe-turning-relief-carving-and-hatching-technology",
    "utilizes_artifact",
    "artifact-polished-bone-arrowheads-styluses-needles-and-antler-hafted-tools",
    "material_culture",
    "Sangam Era",
    "Ivory gravers and chisels were mounted in tough antler handles from the same bone-working toolkit",
    "MacGregor (1985)"
  ],
  [
    "technology-bone-and-antler-arrowhead-point-sawing-abrasion-and-fire-hardening-technology",
    "applies_concept",
    "concept-bone-point-fracture-mechanics-composite-projectile-design-and-microwear",
    "material_culture",
    "Iron Age to Sangam Era",
    "Tang and socket hafting and controlled fire-hardening follow the fracture toughness and composite arrow mechanics of bone and antler",
    "Knecht (1997)"
  ],
  [
    "technology-bone-and-antler-arrowhead-point-sawing-abrasion-and-fire-hardening-technology",
    "produces_artifact",
    "artifact-polished-bone-arrowheads-styluses-needles-and-antler-hafted-tools",
    "material_culture",
    "Iron Age to Sangam Era",
    "Groove-and-splinter extraction, sawing and sandstone abrasion produce polished bone arrowheads, styluses and needles",
    "Keezhadi Excavation Reports"
  ],
  [
    "concept-sangam-hunting-ecology-elephant-tusk-gathering-and-forest-tribal-trade",
    "supplies_material_to",
    "place-keezhadi-ancient-pandya-ivory-and-bone-craft-haven",
    "material_culture",
    "Sangam Era",
    "Kaanavar hill-to-plain barter and chieftain tribute moved wild tusks to the Keezhadi workshops",
    "Akananooru; Keezhadi Excavation Reports"
  ],
  [
    "concept-sangam-hunting-ecology-elephant-tusk-gathering-and-forest-tribal-trade",
    "documented_in",
    "text-sangam-akananooru-and-malaipadukadam-descriptions-of-ivory-and-hunting",
    "material_culture",
    "Sangam Era",
    "Akananooru kurinji poems and Malaipadukadam describe hill hunters, pit-traps, tuskers and hill produce",
    "Malaipadukadam"
  ],
  [
    "place-keezhadi-ancient-pandya-ivory-and-bone-craft-haven",
    "yields_artifact",
    "artifact-keezhadi-carved-ivory-dice-combs-hairpins-and-ear-ornaments",
    "material_culture",
    "Sangam Era",
    "Pallichandai Thidal habitation layers yielded ivory dice, combs, hairpins and ear studs",
    "TNSDA, Keezhadi (2019)"
  ],
  [
    "institution-sangam-ivory-craft-guilds-and-chieftain-hunting-patronage-councils",
    "organizes_practice",
    "technology-ancient-tamil-ivory-lathe-turning-relief-carving-and-hatching-technology",
    "material_culture",
    "Sangam Era to Early Medieval Era",
    "Hereditary ivory carvers in craft streets worked under royal, temple and merchant patronage",
    "Silappatikaram"
  ],
  [
    "institution-sangam-ivory-craft-guilds-and-chieftain-hunting-patronage-councils",
    "controls_resource",
    "concept-sangam-hunting-ecology-elephant-tusk-gathering-and-forest-tribal-trade",
    "material_culture",
    "Sangam Era",
    "Velir chieftain courts assigned hunting rights and claimed wild tusks as tribute",
    "Purananuru"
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
