#!/usr/bin/env python3
"""
Harvester: Batch 72 Corpus 1 - Ancient Tamil Soapnut Poovanthikottai & Shikakai Botanical Washing Chemistry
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
        "slug": "technology-soapnut-pericarp-deseeding-sun-drying-and-saponin-extraction",
        "file": "technology-soapnut-pericarp-deseeding-sun-drying-and-saponin-extraction.md",
        "category": "technology",
        "name_en": "Soapnut Pericarp Deseeding, Solar Curing & Aqueous Saponin Surfactant Extraction",
        "name_ta": "பூவந்திக்கொட்டை விதைநீக்கம், வெயில் உலர்த்தல் மற்றும் சப்போனின் நுரை பிரித்தெடுக்கும் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The drupe-processing craft of the Tiruchengode and Sankari granitic hillocks that turns a raw poovanthikottai berry of Sapindus emarginatus into a storable Kongu-Nadu surfactant. Forest-floor drupes gathered at the leafless December-to-March fruiting peak are trodden in shallow sheet-rock depressions until the two- or three-lobed fruit splits; the single hard black globose seed, inert ballast carrying a rancidity-prone fixed oil, is thumbed out and thrown back to the nursery heap, and only the amber pericarp shell is kept, because the shell alone carries the whole ten to eleven and a half percent hederagenin sapindoside load. Deseeded shells are raked one layer thick across the sun-struck Nagagiri foothill drying yards for three to five days until moisture falls from about fifty-five percent to a leathery ten to twelve percent and water activity drops below 0.6, under the mould threshold, after which they keep two monsoons in a gunny sack. Washing liquor is drawn cold and never boiled: one measure of hand-broken pericarp steeped overnight in ten measures of hard Thirumanimuthar well water, kneaded until the pot throws a dense standing head of foam, then strained off the spent shell.",
        "summary_ta": "திருச்செங்கோடு மற்றும் சங்கரி கருங்கல் குன்றுகளில் வளரும் பூவந்தி மரத்தின் (Sapindus emarginatus) காய்களை நீடித்த நுரைப் பொருளாக மாற்றும் கொங்குநாட்டுத் தொழில்நுட்பம். இலையுதிர் காலமான மார்கழி முதல் பங்குனி வரையிலான காய்ப்புப் பருவத்தில் மரத்தடியில் சேகரிக்கப்படும் காய்கள் பாறைக் குழிவுகளில் மிதித்து உடைக்கப்படுகின்றன; உள்ளே இருக்கும் கரிய கெட்டி விதை எண்ணெய்ச் சத்து கொண்டு கெட்டுப்போகும் தன்மை உடையது என்பதால் அது நீக்கப்பட்டு நாற்றங்காலுக்கே திரும்புகிறது; நுரைத் தரும் சப்போனின் முழுவதும் தோலில் மட்டுமே இருப்பதால் செம்மஞ்சள் நிறத் தோடு மட்டுமே பயன்படுத்தப்படுகிறது. விதை நீக்கிய தோடுகள் நாககிரி அடிவார பாறைத் தளங்களில் ஒரே அடுக்காகப் பரப்பப்பட்டு மூன்று முதல் ஐந்து நாள் வெயிலில் உலர்த்தப்படுகின்றன; ஈரம் ஐம்பத்தைந்து விழுக்காட்டிலிருந்து பத்து முதல் பனிரெண்டு விழுக்காடாகக் குறைந்து பூஞ்சை தாக்காத நிலை எய்துகிறது. நுரைச் சாறு கொதிக்க வைக்காமல் குளிர்ந்த நீரிலேயே எடுக்கப்படுகிறது: ஒரு பங்கு உடைத்த தோட்டை பத்து பங்கு திருமணிமுத்தாறு கிணற்றுக் கடினநீரில் இரவு முழுதும் ஊறவிட்டு, கையால் பிசைந்து அடர்ந்த நுரை எழும்வரை கடைந்து வடிகட்டுவது வழக்கம்.",
        "sources": [
            "Tamil Nadu Forest Department Non-Timber Forest Produce Collection Records, Namakkal Division",
            "Oral Testimony of Tiruchengode and Sankari Soapnut Drupe Processors",
            "Wealth of India: Raw Materials, Sapindus Emarginatus Monograph"
        ],
        "content": "# Soapnut Pericarp Deseeding, Solar Curing & Aqueous Saponin Surfactant Extraction\n\nIn the thorn-scrub country around **Tiruchengode** (திருச்செங்கோடு) and the fort hillock of **Sankari**, the soapnut is never called a nut. The tree is **poovanthi**, its fruit **poovanthikottai** (பூவந்திக்கொட்டை), and the whole craft of the Kongu-Nadu drupe yards rests on a single piece of knowledge: *the wash is in the skin, not in the stone*.\n\n## 1. Gathering the Leafless-Season Drupe\n\n**Sapindus emarginatus** Vahl sheds its leaves and carries fruit in the dry months from Margazhi to Panguni. The drupes are not plucked green; they are let fall and swept off the granite litter floor, because only a drupe that has ripened on the branch to a translucent amber has finished laying down its saponin. A mature field-bund tree gives thirty to fifty kilograms of drupe in a season. Collectors reject the wrinkled, light, rattling fruit — a rattle means the pericarp has dried away from the seed and the shell has gone thin.\n\n## 2. Treading and Deseeding\n\nThe two- or three-lobed fruit is heaped into shallow natural depressions in the sheet-rock and trodden barefoot, not pounded: a pestle shatters the seed and smears its fixed oil through the shell. The hard, black, globose seed, about a centimetre across, is thumbed free and set aside. It is deliberately discarded from the wash stock for two reasons — it is inert ballast with no surfactant value, and it carries roughly a quarter of its weight in a fatty oil that turns rancid and leaves a stale smell on cloth. Sound seed goes back to the **nursery heap** for sowing along field bunds; the rest is fuel.\n\n## 3. Solar Curing on the Nagagiri Foothill Yards\n\nDeseeded shells are raked out one layer thick on the exposed granite of the **Nagagiri** foothills, where the stone stores afternoon heat and dries from beneath as well as above. Three to five clear days bring the moisture from about fifty-five percent down to a leathery ten to twelve percent, and the **water activity below 0.6** — the point past which no mould will take hold. The shell darkens from pale amber to a dark russet and becomes pliant rather than brittle; a shell that snaps has been over-dried and will powder in the sack. Cured this way, a gunny of pericarp holds its foaming strength through two monsoons.\n\n## 4. Cold Aqueous Extraction\n\nThe liquor is drawn **cold**. One measure of hand-broken pericarp is steeped overnight in ten measures of the hard **Thirumanimuthar** well water, then kneaded in the pot until a dense standing head of foam rises and holds. The spent shell is strained out and can be re-steeped twice at falling strength. Boiling is avoided on purpose: hot water pulls more solids but hydrolyses the glycoside, darkens the liquor to a tea-brown and kills the foam. The same cold liquor, drawn at double strength, is the stock from which the household's vessel-scouring pastes and cloth-washing baths are set.\n",
    },
    {
        "slug": "technology-shikakai-pod-roasting-herbal-powder-pulverization-and-oil-bath-scrub",
        "file": "technology-shikakai-pod-roasting-herbal-powder-pulverization-and-oil-bath-scrub.md",
        "category": "technology",
        "name_en": "Shikakai Pod Par-Roasting, Fenugreek Compounding & Enriched Herbal Bath Powder Pulverization",
        "name_ta": "சிகைக்காய் நெற்று வறுத்தல், வெந்தயக் கலவை மற்றும் மூலிகைக் குளியல் பொடி அரைக்கும் முறை",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The dry-milling trade of the Tiruchengode and Sankari powder sheds, which converts leathery Acacia concinna pods off the Kongu scrub into a free-flowing compounded bath powder. Pods are first par-roasted, not cooked: turned continuously on a shallow cast-iron vaanali held between sixty and eighty degrees until the moisture drops under eight percent and the pod loses its rubbery bend and fractures cleanly, which also kills pod-borer larvae and the lipases that stale a stored powder. Shed masters hold that fire down hard, because past about a hundred and twenty degrees the glycosidic bond of the pod saponin hydrolyses and the powder turns rich brown and foam-dead. Brittle pods go to the hand kal-chakku stone mill with the compounding fraction weighed against them: ten parts roasted pod, four parts cured poovanthikottai pericarp for surfactant strength, two parts vendhayam fenugreek whose galactomannan mucilage gives the comb-slip the saponins strip away, one part semparuthi leaf for the same slip in wet form, and one part kadukkai myrobalan as astringent. The ground mass is sieved through a silk-cloth sixty-to-eighty mesh for scalp work; the coarse thirty-mesh tailings are never thrown out but kept back for scouring brass.",
        "summary_ta": "கொங்கு புதர்க்காடுகளில் கிடைக்கும் சிகைக்காய் (Acacia concinna) நெற்றுகளை நன்கு உதிரும் மூலிகைக் குளியல் பொடியாக மாற்றும் திருச்செங்கோடு, சங்கரி பொடி ஆலைகளின் தொழில். நெற்றுகள் முதலில் வறுக்கப்படுகின்றன ஆனால் வேகவைக்கப்படுவதில்லை: அறுபது முதல் எண்பது பாகை வெப்பத்தில் வாணலியில் இடைவிடாமல் புரட்டி, ஈரம் எட்டு விழுக்காட்டுக்குக் கீழே இறங்கி நெற்று வளையாமல் நொறுங்கும் நிலைக்கு வரும்வரை வறுக்கப்படுகிறது; இது நெற்றுப் புழுக்களையும் பொடியைக் கெடுக்கும் நொதிகளையும் அழிக்கிறது. நூற்றிருபது பாகைக்கு மேல் சென்றால் சப்போனின் கிளைக்கோசைடுப் பிணைப்பு உடைந்து பொடி கருத்து நுரையிழக்கும் என்பதால் தீ கட்டுப்படுத்தப்படுகிறது. நொறுங்கும் நெற்றுகள் கைக் கல்சக்கு மில்லில் கலவை அளவுகளுடன் அரைக்கப்படுகின்றன: பத்து பங்கு வறுத்த நெற்று, நான்கு பங்கு உலர்ந்த பூவந்திக்கொட்டைத் தோடு, இரண்டு பங்கு வெந்தயம், ஒரு பங்கு செம்பருத்தி இலை, ஒரு பங்கு கடுக்காய். அரைத்த கலவை பட்டுத் துணி சல்லடையில் அறுபது முதல் எண்பது மெஷ் அளவில் சலிக்கப்படுகிறது; முப்பது மெஷ் கரடுப் பகுதி வீசப்படாமல் பித்தளைப் பாத்திரம் துப்புரவு செய்யப் பயன்படுகிறது.",
        "sources": [
            "Oral Testimony of Tiruchengode Kal-Chakku Powder Shed Masters",
            "Siddha Materia Medica Entries on Sigaikai and Vendhayam Compounding",
            "Sankari Mandi Herbal Powder Grading and Blend Ledgers"
        ],
        "content": "# Shikakai Pod Par-Roasting, Fenugreek Compounding & Enriched Herbal Bath Powder Pulverization\n\nThe powder sheds behind the **Tiruchengode** weekly market and at the **Sankari** fort crossing do one thing: they take a leathery pod and a hard shell and give back a dry, pale, free-flowing powder that will foam the instant it meets water. The trade has two rules, and both are about heat.\n\n## 1. Par-Roasting, Not Cooking\n\n**Acacia concinna** (சிகைக்காய்) pods come in from the Kolli and Kalrayan scrub still bending like leather. They are turned continuously on a shallow cast-iron **vaanali** kept only between **sixty and eighty degrees** — hand-hot, never smoking. The target is moisture **under eight percent**, at which the pod stops bending and fractures cleanly under the mill stone. The same low roast kills pod-borer larvae and denatures the lipases that would otherwise stale a stored powder within a season.\n\nThe second rule is the shed master's whole expertise: **keep the fire down**. Past roughly **a hundred and twenty degrees** the glycosidic bond of the pod saponin hydrolyses, the aglycone drops out, and the powder darkens to a rich brown that looks well-made and foams like dust. A browned batch is sold off as vessel-scouring grit, never as bath powder.\n\n## 2. The Compounded Fraction\n\nPure pod powder cleans but leaves hair squeaking and tangled, so the Tiruchengode blend is weighed, not guessed:\n\n| Part | Component | Function |\n|---|---|---|\n| 10 | Par-roasted *Acacia concinna* pod | Primary saponin, mild astringency |\n| 4 | Cured poovanthikottai pericarp | Surfactant strength and foam volume |\n| 2 | **Vendhayam** fenugreek | Galactomannan mucilage for comb-slip |\n| 1 | **Semparuthi** leaf | Wet-state slip and detangling |\n| 1 | **Kadukkai** myrobalan | Tannin astringent, scalp tightening |\n\nThe fenugreek is the critical addition. Saponins strip the sebum film that lubricates the hair shaft, so a saponin-only wash raises wet-comb friction sharply; the galactomannan laid down by the fenugreek fraction replaces that lubricity with a hydrated polysaccharide film, which is why the blend combs out where the single-herb powder does not.\n\n## 3. The Kal-Chakku and the Sieve\n\nBrittle pods and shell go together into the hand **kal-chakku** stone mill, turned slowly so the stones do not heat the charge. The ground mass is then sieved through stretched silk cloth at **sixty to eighty mesh** for scalp work. What stays on the sieve — the thirty-mesh tailings of fibre and shell edge — is never discarded; it is bagged separately as the abrasive fraction for brass and bronze scouring, so the shed wastes nothing.\n\n## 4. At the Oil-Bath Scrub\n\nThe powder is not used dry. A walnut of it is slaked into a thin paste with cold water and worked into oiled hair from the crown outward, then down the oiled body, where the grit of the coarser fraction does the mechanical work and the saponin lifts the oil. It is worked, never lathered hard, and the eyes are kept shut: the pod saponins are strongly irritant to the conjunctiva, which is exactly why Tamil households teach children to bend forward over the drain through the whole wash.\n",
    },
    {
        "slug": "artifact-stone-mortar-ground-poovanthikottai-and-fragrant-shikakai-culinary-cleaners",
        "file": "artifact-stone-mortar-ground-poovanthikottai-and-fragrant-shikakai-culinary-cleaners.md",
        "category": "artifact",
        "name_en": "Mortar-Pounded Soapnut Surfactant Concoctions, Shikakai Powders & Brass Cleaning Pastes",
        "name_ta": "உரலில் இடித்த பூவந்திக்கொட்டை சாறு, சிகைக்காய்ப் பொடிகள் மற்றும் பித்தளைப் பாத்திர துப்புரவுக் குழம்புகள்",
        "era": "Classical to Modern Era",
        "year_start": -200,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The finished washing goods that leave a Tiruchengode or Sankari household and the Kongu-Nadu botanical mandi, all of them struck in the wooden ural and ulakkai rather than ground on a slab. First, poovanthi sattru, the twice-pounded soapnut concoction: cured pericarp bruised in the mortar with a splash of water until it yields a viscous straw-coloured liquor measured out in azhakku and padi for the washing of silk, ritual bronzes and the hair of the household. Second, the sieved compounded shikakai bath powder, folded into palm-leaf and later newspaper cones of a single bath's weight, sold by the padi at the weekly santhai and graded by colour, a pale biscuit powder commanding twice the browned one. Third, the distinctive Kongu brass paste, a worked mixture of pounded soapnut pericarp, sour tamarind pulp, sieved paddy-husk ash and a pinch of Sankari red earth, in which three separate agents act together: the saponin emulsifies burnt ghee, the tamarind tartaric acid strips cupric tarnish, and the ash with the red earth supplies a fine non-scoring abrasive for the vessel wall.",
        "summary_ta": "திருச்செங்கோடு, சங்கரி வீடுகளிலும் கொங்குநாட்டு மூலிகை மண்டிகளிலும் தயாராகும் துப்புரவுப் பொருட்கள் — அனைத்தும் அம்மியில் அரைக்கப்படாமல் மரவுரலில் உலக்கையால் இடிக்கப்படுபவை. முதலாவது பூவந்தி சாறு: உலர்ந்த தோட்டை சிறிது நீர் தெளித்து உரலில் இடித்து எடுக்கப்படும் வைக்கோல் நிற பிசுபிசுப்பான சாறு, ஆழாக்கு, படி அளவுகளில் அளந்து பட்டுத் துணி, வெண்கல வழிபாட்டுப் பாத்திரம், கூந்தல் ஆகியவற்றைக் கழுவப் பயன்படுகிறது. இரண்டாவது சலித்த சிகைக்காய்க் குளியல் பொடி: ஒரு குளியல் அளவில் பனையோலைக் கூடுகளில் மடித்து வாரச் சந்தையில் படிக்கணக்கில் விற்கப்படுகிறது; வெளிர் நிறப் பொடிக்கு கருத்த பொடியைவிட இரு மடங்கு விலை. மூன்றாவது கொங்கு பித்தளைக் குழம்பு: இடித்த பூவந்தித் தோடு, புளிக் கூழ், சலித்த உமி சாம்பல், சிறிதளவு சங்கரி செம்மண் சேர்த்த கலவை; இதில் சப்போனின் நெய்க் கறையைக் கரைக்கிறது, புளியின் அமிலம் செம்புக் களிம்பை நீக்குகிறது, சாம்பலும் செம்மண்ணும் பாத்திரத்தைக் கீறாத நுண் தேய்ப்புப் பொருளாகச் செயல்படுகின்றன.",
        "sources": [
            "Household Inventories of Tiruchengode Taluk, Namakkal District",
            "Sankari Weekly Santhai Herbal Powder Price Lists",
            "Oral Testimony of Kongu-Nadu Brass Vessel Cleaning Practice"
        ],
        "content": "# Mortar-Pounded Soapnut Surfactant Concoctions, Shikakai Powders & Brass Cleaning Pastes\n\nEverything in this dossier is struck in the **ural** (உரல்) with the **ulakkai** pestle, not ground on the flat ammi. The distinction is functional: grinding on a slab smears and heats the charge, while the vertical strike of the pestle bruises the fibrous pericarp open and lets the saponin wash out of it.\n\n## 1. Poovanthi Sattru — The Pounded Soapnut Concoction\n\nCured pericarp is wetted with a splash of water and pounded twice over in the mortar until it gives up a **viscous straw-coloured liquor** that holds a head of foam for the better part of an hour. It is measured in the household measures — **azhakku** and **padi** — and drawn at three strengths:\n\n- *Weak (1:12)* — for the washing of silk and fine cotton, where a strong liquor would strip dye.\n- *Standard (1:10)* — for hair, after oil.\n- *Strong (1:5)* — for ritual bronzes and the annual scouring of the vessel shelf.\n\n## 2. The Sieved Bath Powder as a Market Good\n\nThe compounded shikakai powder leaves the shed as a trade article, folded into **palm-leaf cones** of a single bath's weight — in living memory, newspaper. It is sold by the **padi** at the weekly santhai, and it is graded entirely by eye, on colour. A **pale biscuit** powder, proof of a low par-roast, fetches roughly twice the price of a browned one, because the buyers of Kongu-Nadu read brown as foam-dead. Good powder is also judged by smell: it should carry the sour-green note of the pod, with no toasted or oily edge.\n\n## 3. The Kongu Brass Paste\n\nThe household paste for **pithalai** brass and bronze is the most instructive object in the set, because it is a three-agent formulation arrived at empirically:\n\n| Component | Agent | Action |\n|---|---|---|\n| Pounded soapnut pericarp | Triterpenoid saponin | Emulsifies burnt ghee and food lipid |\n| Sour tamarind pulp | Tartaric acid | Dissolves cupric and cuprous tarnish |\n| Sieved paddy-husk ash | Amorphous silica | Fine abrasive, soft on the vessel wall |\n| Pinch of Sankari red earth | Ferruginous clay | Body, polish, final burnish |\n\nNo one agent would do. Saponin alone leaves the green-black tarnish; tamarind alone leaves the grease; ash alone, if taken coarse, scores the metal. The paste is worked on with a coconut-husk coil, then the vessel is rinsed in water and wiped dry at once, because a wet brass surface re-tarnishes within hours in Kongu humidity.\n\n## 4. Why These Goods Travel\n\nAll three keep. The liquor holds a week in an unglazed pot, the powder a year in a dry tin, and the paste is mixed fresh each festival. That shelf life is what made them trade goods of the Tiruchengode and Sankari mandi rather than purely domestic preparations.\n",
    },
    {
        "slug": "artifact-perforated-brass-cleansing-strainers-and-earthenware-foaming-pots",
        "file": "artifact-perforated-brass-cleansing-strainers-and-earthenware-foaming-pots.md",
        "category": "artifact",
        "name_en": "Perforated Brass Cleansing Strainers, Scrubbing Coconut Husk Coils & Clay Foaming Pots",
        "name_ta": "துளையிட்ட பித்தளை வடிகட்டிகள், தேங்காய் நார்த் துடைப்பான்கள் மற்றும் களிமண் நுரைப்பான்கள்",
        "era": "Classical to Modern Era",
        "year_start": -200,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The hardware of a Kongu-Nadu washing corner at Tiruchengode, three objects that between them handle every physical problem the botanical wash creates. The perforated brass vadikatti strainer, a shallow spun dish of thirty to sixty fine punched holes with a riveted tang handle, is the indispensable one: soapnut liquor carries shredded pericarp fibre and shikakai pod husk that will matt into oiled hair and clog a drain, so every pot of liquor is passed through the vadikatti, whose interior is deliberately left untinned because the mildly acidic extract would lift a tin wash. The thumbu, a tight coil of retted coconut husk bound with its own fibre into a fist-sized scrubber, is the abrasive, chosen over river sand or potsherd because coir carries no mineral grit and so takes burnt residue off a brass wall without scoring the soft alloy. The third is the unglazed earthenware foaming pot, a wide-mouthed low-bellied chatti whose porous wall sweats and evaporatively cools the steeping liquor by several degrees, holding the overnight cold macerate below the temperature at which the saponin glycoside begins to break and the foam falls.",
        "summary_ta": "திருச்செங்கோட்டு கொங்குநாட்டு வீட்டுக் குளியல், பாத்திரம் கழுவும் மூலையின் கருவிகள் மூன்று; இவை துப்புரவின் ஒவ்வொரு இயற்பியல் சிக்கலையும் கையாளுகின்றன. முதலாவது துளையிட்ட பித்தளை வடிகட்டி: முப்பது முதல் அறுபது நுண் துளைகளுடன், பிடி கைப்பிடி பொருத்திய ஆழமற்ற தட்டு. பூவந்திச் சாற்றிலும் சிகைக்காய்ச் சாற்றிலும் கலந்து வரும் தோடு நார் எண்ணெய்த் தலையில் சிக்கிக்கொள்ளும் என்பதால் ஒவ்வொரு சாற்றுப் பாத்திரமும் இதன் வழியே வடிகட்டப்படுகிறது; சாறு சற்றே அமிலத்தன்மை கொண்டதால் உள்பக்கம் வெள்ளீயம் பூசப்படுவதில்லை. இரண்டாவது தும்பு: தேங்காய் நாரைச் சுருட்டி அதன் நாரால் கட்டிய முஷ்டி அளவுத் துடைப்பான்; ஆற்று மணலையோ ஓட்டுத் துண்டையோ விட்டு இது தேர்ந்தெடுக்கப்படுவதற்குக் காரணம் நாரில் கனிம மணல் இல்லாததால் மென்மையான பித்தளையைக் கீறாமல் கறையை நீக்குகிறது. மூன்றாவது மண் நுரைப்பான்: அகன்ற வாயுடைய, துளைப் பொருண்மை கொண்ட சட்டி; அதன் சுவர் வியர்த்து ஆவியாதல் மூலம் ஊறவைத்த சாற்றைச் சில பாகை குளிர்வித்து, சப்போனின் உடைந்து நுரை அழியும் வெப்பத்திற்குக் கீழே வைத்திருக்கிறது.",
        "sources": [
            "Namakkal District Household Metalware and Earthenware Surveys",
            "Oral Testimony of Tiruchengode Washing-Corner Practice",
            "Kongu-Nadu Village Potter and Brazier Workshop Inventories"
        ],
        "content": "# Perforated Brass Cleansing Strainers, Scrubbing Coconut Husk Coils & Clay Foaming Pots\n\nA Kongu-Nadu washing corner at **Tiruchengode** holds three objects, and each one answers a specific physical problem that botanical surfactants create.\n\n## 1. The Vadikatti — Perforated Brass Strainer\n\nThe **vadikatti** (வடிகட்டி) is a shallow spun brass dish of **thirty to sixty punched holes** with a riveted tang handle. Its necessity is easy to miss. A cold soapnut macerate is not a clear solution; it carries shredded pericarp fibre, and a shikakai liquor carries pod husk and seed fragment. Poured unfiltered onto oiled hair, that debris mats into the shaft and has to be picked out strand by strand, and poured down a drain it packs into a plug. So every pot of liquor passes through the vadikatti.\n\nOne detail of its making is pure chemistry: the interior is **deliberately left untinned**. Kongu braziers tin the insides of cooking vessels, but not this one, because the mildly acidic extract — the liquor sits near pH 4.5 to 5.5 — slowly lifts a tin wash, and flaking tin in the wash water is worse than a bare brass face.\n\n## 2. The Thumbu — Coconut Husk Coil\n\nThe **thumbu** (தும்பு) is a tight fist-sized coil of retted coconut husk, bound with its own fibre. It is the abrasive of the washing corner, and it was chosen against two obvious rivals. River sand cuts fast but is a mineral grit that scores brass; a potsherd edge cuts faster still and gouges. Coir carries **no mineral phase at all**, so it works almost entirely by fibre stiffness: hard enough to shear a carbonised food film off a vessel wall, far too soft to scratch a brass or bronze alloy. It is also cheap, locally made, and composts.\n\n## 3. The Unglazed Foaming Pot\n\nThe **chatti** used for steeping is a wide-mouthed, low-bellied, **unglazed** earthenware pot, and it is unglazed on purpose. Water wicks through the porous wall and evaporates from the outside, holding the contents several degrees below ambient through a hot Kongu night. That matters because the whole extraction is built on staying cold: warmth begins the hydrolysis of the saponin glycoside, the liquor darkens and the foam head falls. A glazed or metal vessel steeping overnight in the same room yields a visibly weaker wash by morning. The wide mouth serves the second purpose — it lets the liquor be kneaded and whipped by hand to raise the foam before straining.\n\n## 4. As an Assemblage\n\nRead together, the three objects say that the Tiruchengode washing corner was engineered: a cooling vessel to protect the surfactant, a filter to remove the fibre the surfactant comes wrapped in, and a non-mineral abrasive to supply the mechanical work the surfactant cannot do alone.\n",
    },
    {
        "slug": "concept-triterpenoid-saponin-micellar-cleansing-and-lipid-emulsification-physics",
        "file": "concept-triterpenoid-saponin-micellar-cleansing-and-lipid-emulsification-physics.md",
        "category": "concept",
        "name_en": "Triterpenoid Saponin Micellar Kinetics, Low-pH Scalp Acid Mantle Protection & Grease Emulsification",
        "name_ta": "டிரைடெர்பெனாய்டு சப்போனின் மைசெல்லார் இயங்கியல், குறைந்த கார அமிலத் தோல் பாதுகாப்பு மற்றும் கொழுப்புப் படல நீக்கம்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The colloid physics that explains why a cold Tiruchengode soapnut liquor outperforms soap in Kongu-Nadu well water, read as surfactant engineering rather than as pharmacology. Sapindus pericarp saponins are hederagenin triterpenes bearing sugar chains, making them large non-ionic amphiphiles: they adsorb at the air-water interface per the Gibbs isotherm, dropping surface tension from seventy-two to roughly thirty-eight to forty-five millinewtons per metre, and aggregate above a critical micelle concentration near six-tenths to one gram per litre into small micelles of low aggregation number. Because the head group is an uncharged glycoside and not a carboxylate, the decisive advantage follows: the molecule cannot be precipitated by the calcium and magnesium of three-hundred-to-six-hundred-parts-per-million hard groundwater, so it leaves no lime-soap scum of calcium stearate on cloth, vessel or hair, and the surfactant has no Krafft point to fall below in a cold-water wash, only a far-off cloud point. Oil is removed by roll-up of the sebum film as the contact angle rises, then by snap-off and micellar solubilisation into the hydrophobic core. The liquor sits at pH four and a half to five and a half, inside the acid mantle, so keratin is never driven toward the alkaline swelling that lifts cuticle scales, and the one real hazard is the membranolytic, sharply conjunctiva-irritant action of the same saponins.",
        "summary_ta": "திருச்செங்கோட்டுக் குளிர்ந்த பூவந்திச் சாறு கொங்குநாட்டுக் கடின நீரில் சோப்பைவிடச் சிறப்பாகச் செயல்படுவதற்கான கூழ்மவியல் இயற்பியல். பூவந்தித் தோட்டின் சப்போனின்கள் ஹெடராஜெனின் டிரைடெர்பீன் அடித்தளத்துடன் சர்க்கரைச் சங்கிலி கொண்ட பெரிய மின்சுமை இல்லாத நீரிழுப்பு-எண்ணெயிழுப்பு மூலக்கூறுகள்: காற்று-நீர் இடைமுகத்தில் ஒட்டிக்கொண்டு பரப்பு இழுவிசையை எழுபத்திரண்டிலிருந்து முப்பத்தெட்டு முதல் நாற்பத்தைந்து மில்லிநியூட்டன் வரை இறக்குகின்றன; லிட்டருக்கு பூஜ்ஜியம் புள்ளி ஆறு முதல் ஒரு கிராம் அளவில் மைசெல்கள் உருவாகின்றன. தலைப்பகுதி மின்சுமையற்ற கிளைக்கோசைடாக இருப்பதால் முக்கியமான நன்மை கிடைக்கிறது: முந்நூறு முதல் அறுநூறு பிபிஎம் கடினத்தன்மை கொண்ட நிலத்தடி நீரின் கால்சியம், மாக்னீசியத்தால் இது வீழ்படிவாகாது; எனவே துணியிலோ பாத்திரத்திலோ கூந்தலிலோ சுண்ணாம்புச் சோப்புப் படிவு தங்குவதில்லை, குளிர்ந்த நீரில் செயலிழக்கும் கிராஃப்ட் புள்ளியும் இதற்கு இல்லை. எண்ணெய் முதலில் தொடுகோணம் உயர்ந்து சுருண்டு விலகி, பின்பு மைசெல் உட்கருவில் கரைந்து நீங்குகிறது. சாறு 4.5 முதல் 5.5 காடித்தன்மையில் இருப்பதால் முடியின் கெரட்டின் கார வீக்கத்திற்குச் செல்வதில்லை; ஒரே உண்மையான அபாயம் இதே சப்போனின்களின் சவ்வுக்கரைப்புத் தன்மையும் கண் எரிச்சலும் மட்டுமே.",
        "sources": [
            "Colloid and Surface Chemistry Studies on Sapindus Saponin Surfactants",
            "Water Quality Reports for Namakkal and Salem District Hard Groundwater",
            "Journal of Surfactants and Detergents, Natural Saponin Micellization Data"
        ],
        "content": "# Triterpenoid Saponin Micellar Kinetics, Low-pH Scalp Acid Mantle Protection & Grease Emulsification\n\nThe question this dossier answers is narrow and physical: *why does a cold pot of Tiruchengode soapnut liquor wash better in Kongu well water than a bar of soap does?* The answer is not that it is gentler. It is that it is a different class of surfactant.\n\n## 1. The Molecule\n\nThe surfactants of **Sapindus emarginatus** pericarp are **hederagenin triterpenes** carrying oligosaccharide chains — the sapindosides. That architecture makes them large, bulky **non-ionic amphiphiles**: a rigid pentacyclic hydrophobe and an uncharged sugar head.\n\n## 2. Interface and Micelle\n\nIn water they adsorb at the air-water interface in accordance with the **Gibbs adsorption isotherm**, lowering surface tension from **72 mN/m** to roughly **38-45 mN/m**. Above a **critical micelle concentration of about 0.6 to 1.0 g/L** they aggregate — into micelles of notably **low aggregation number**, because the bulky triterpene core and large head pack poorly. That is also why the foam is dense and persistent rather than loose.\n\n## 3. The Hard-Water Advantage\n\nHere the uncharged head group decides everything. A carboxylate soap in hard water reacts with dissolved calcium and magnesium to precipitate **calcium stearate**, the grey lime-soap scum that greys cloth, dulls brass and leaves hair coated. The groundwater of Namakkal and Salem districts runs **300 to 600 ppm hardness**. A non-ionic glycoside has nothing for a divalent cation to bind, so:\n\n- it **cannot be precipitated** by hard water;\n- it leaves **no scum** on cloth, vessel or hair;\n- its activity is nearly independent of water hardness.\n\nA second cold-water advantage follows from the same fact. Ionic surfactants have a **Krafft point** below which they crystallise out and stop working, which is why cold-water soap washing is poor. Non-ionic saponins have no Krafft point — only a **cloud point**, far above any temperature a wash pot sees. The Tiruchengode practice of extracting and washing cold is therefore not a compromise; it is the correct operating regime.\n\n## 4. How the Oil Actually Leaves\n\nRemoval of the sebum or sesame-oil film proceeds in a sequence: saponin adsorbs at the oil-water boundary, the **contact angle rises** and the film **rolls up** into beads; the beads **snap off** under mechanical work from hand or coir; the dispersed oil is then **solubilised into the hydrophobic micelle core** and carried away in the rinse. The coarse abrasive fraction of a bath powder exists to supply step two.\n\n## 5. pH and the Acid Mantle\n\nThe liquor sits at **pH 4.5 to 5.5** — within the skin and scalp acid mantle. Keratin is never driven toward alkaline swelling, so the cuticle scales stay flat and the shaft keeps its gloss. This is the sharpest contrast with alkaline soap at pH 9 to 10, which swells the cortex and roughens the cuticle.\n\n## 6. The Real Hazard\n\nThe same amphiphiles are **membranolytic**: they insert into lipid bilayers, which is measured as a haemolytic index and is why saponin extracts are sharply irritant to the conjunctiva and must never be swallowed. The received household discipline — eyes shut, head bent forward, never a mouthful — is a correct response to a real toxicological property, not a superstition.\n",
    },
    {
        "slug": "concept-tiruchengode-granitic-dry-deciduous-scrub-and-sapindus-emarginatus-terroir",
        "file": "concept-tiruchengode-granitic-dry-deciduous-scrub-and-sapindus-emarginatus-terroir.md",
        "category": "concept",
        "name_en": "Tiruchengode Granitic Outcrops, Dry Scrub Foothills & Sapindus Emarginatus Agro-Ecology",
        "name_ta": "திருச்செங்கோட்டு கருங்கல் பாறை அடிவாரம், உலர்ந்த புதர் நிலம் மற்றும் பூவந்தி மர வேளாண் சூழலியல்",
        "era": "Prehistoric to Modern Era",
        "year_start": -1000,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The terroir argument for why the poovanthi tree of Tiruchengode yields a stronger washing drupe than the same species grown on irrigated land. The Tiruchengode and Sankari country is charnockite and hornblende-biotite gneiss, weathering to shallow gravelly red ferruginous loam over sheet rock, with the Nagagiri inselberg rising abruptly out of it and the Thirumanimuthar carrying its drainage north to the Cauvery. Rainfall is a thin seven hundred and fifty to eight hundred and thirty millimetres falling mostly in the retreating north-east monsoon, which with free-draining shallow soil produces a genuine southern dry deciduous thorn scrub in the Mullai register, where Sapindus emarginatus grows in a characteristic association with Albizia amara and Acacia species. The working proposition of the drupe trade is that water stress concentrates saponin: a hillock tree on three feet of gravel sets a smaller drupe with a thicker, resinous, high-saponin pericarp, while the same tree on wet land throws leaf and a plump thin-shelled fruit that foams poorly. The tree is never planted in groves but on field bunds, village commons and temple approaches, takes fifteen to twenty years to full bearing, flowers before the leafless dry season and fruits from Margazhi to Panguni when nothing else in the scrub is in fruit.",
        "summary_ta": "நீர்ப்பாசன நிலத்தில் வளரும் அதே இனத்தைவிட திருச்செங்கோட்டுப் பூவந்தி மரம் வலுவான நுரைக் காயைத் தருவது ஏன் என்பதற்கான நிலவியல் விளக்கம். திருச்செங்கோடு, சங்கரி பகுதி சார்னோக்கைட் மற்றும் ஹார்ன்பிளெண்ட்-பயோடைட் நைஸ் பாறையால் ஆனது; மேலே பாறையை ஒட்டிய ஆழமற்ற சரளைக் கலந்த செம்மண் படிவு; அதனிடையே நாககிரிக் குன்று செங்குத்தாக எழுகிறது; திருமணிமுத்தாறு இதன் வடிநீரைக் காவிரியில் கொண்டு சேர்க்கிறது. எழுநூற்று ஐம்பது முதல் எண்ணூற்று முப்பது மில்லிமீட்டர் மட்டுமே மழை, அதுவும் பெரும்பாலும் வடகிழக்குப் பின்வாங்கு பருவத்தில். இதனால் முல்லைத் திணைக்குரிய உண்மையான தென்னிந்திய உலர் இலையுதிர் முள்புதர்க் காடு உருவாகி, அதில் பூவந்தி மரம் உசிலை, கருவேல வகைகளுடன் சேர்ந்து வளர்கிறது. காய் வணிகத்தின் கோட்பாடு எளிது: நீர்ப் பற்றாக்குறை சப்போனினைச் செறிவாக்குகிறது — சரளைக் குன்றில் வளரும் மரம் சிறிய ஆனால் தடிமனான, பிசின் நிறைந்த, அதிக சப்போனின் கொண்ட தோட்டைத் தருகிறது; ஈர நிலத்து மரம் இலை வளர்த்து, மெல்லிய தோடுடைய பெரிய காயைத் தந்து குறைவாகவே நுரைக்கிறது. இந்த மரம் தோப்பாக நடப்படுவதில்லை; வரப்புகளிலும் ஊர் பொதுநிலத்திலும் கோயில் வழிகளிலும் வளர்கிறது, பதினைந்து முதல் இருபது ஆண்டுகளில் முழு காய்ப்புக்கு வருகிறது.",
        "sources": [
            "Geological Survey of India District Resource Map, Namakkal and Salem",
            "Tamil Nadu Forest Working Plans for Southern Dry Deciduous Thorn Scrub",
            "Agro-Ecological Field Surveys of Sapindus Emarginatus on Kongu Field Bunds"
        ],
        "content": "# Tiruchengode Granitic Outcrops, Dry Scrub Foothills & Sapindus Emarginatus Agro-Ecology\n\nAsk a Tiruchengode drupe buyer why he will not take soapnut from an irrigated block and he will say the shell is thin. That judgement is a terroir argument, and it holds up.\n\n## 1. The Rock and the Soil\n\n**Tiruchengode** and **Sankari** sit on **charnockite** and **hornblende-biotite gneiss** of the Peninsular shield. It weathers to a **shallow, gravelly, red ferruginous loam** lying directly over sheet rock — often less than a metre deep on the slopes. Out of this rises the **Nagagiri** inselberg, a steep monadnock of resistant gneiss standing abruptly above the plain, and the **Thirumanimuthar** gathers the drainage and carries it north to the **Cauvery**.\n\n## 2. The Rainfall Regime\n\nRainfall is thin: **750 to 830 mm** a year, most of it in the **retreating north-east monsoon** between October and December, with a long hot dry spell from February. Thin rain on free-draining shallow soil over rock gives a short effective growing season and a severe pre-monsoon water deficit.\n\n## 3. The Vegetation\n\nThe result is a genuine **southern dry deciduous thorn scrub** in the **Mullai** register — not degraded forest but the climatic climax for this rainfall. **Sapindus emarginatus** occurs here in a characteristic association with **Albizia amara**, **Acacia** species and Dodonaea, as scattered emergents over a thorny understorey.\n\n## 4. The Terroir Proposition\n\nThe drupe trade's working rule is that **water stress concentrates saponin**:\n\n| Growing site | Habit | Drupe | Wash value |\n|---|---|---|---|\n| Hillock gravel, 2-3 ft soil | Slow, sparse crown | Small, thick resinous pericarp | High saponin, strong foam |\n| Irrigated wet land | Vigorous, leafy | Large, plump, thin shell | Low saponin, poor foam |\n\nThe mechanism is the ordinary one for secondary metabolites: under stress the tree partitions carbon away from growth and into defensive glycosides, and in *Sapindus* those defensive glycosides are precisely the surfactant.\n\n## 5. Where the Tree Actually Stands\n\nPoovanthi is almost never planted in groves. It stands on **field bunds**, in **village commons**, along **temple approach roads** and on the hillock slopes — a tree of the margins, requiring no care and no water. It takes **fifteen to twenty years** to full bearing, which is why it is inherited rather than planted for profit. It flowers at the end of the wet season and fruits from **Margazhi to Panguni**, through the dry months when almost nothing else in the scrub is in fruit, so the drupe harvest fills exactly the lean agricultural season — one of the reasons collection became a secondary livelihood rather than a trade of its own.\n",
    },
    {
        "slug": "concept-sangam-ennei-aattal-sesame-oil-anointing-and-shikakai-ablution-rituals",
        "file": "concept-sangam-ennei-aattal-sesame-oil-anointing-and-shikakai-ablution-rituals.md",
        "category": "concept",
        "name_en": "Sangam Friday Oil-Anointing Rituals, Ennei-Aattal Ablutions & Royal Cleansing Canons",
        "name_ta": "சங்ககால வெள்ளிக்கிழமை நல்லெண்ணெய்க் குளியல் மரபு, எண்ணெய் ஆடல் மற்றும் அரச தூய்மை நெறிமுறைகள்",
        "era": "Sangam to Medieval Era",
        "year_start": -300,
        "year_end": 1300,
        "thinai": "mullai",
        "summary_en": "The social and calendrical ordering of the Tamil oil-and-saponin wash, in which the cleanser is inseparable from the oil it is designed to remove. In Kongu-Nadu usage the ennei-aattal is fixed to the week: Friday for the women of the house and Tuesday or Saturday for the men, never on the day of a death-rite or a fast, and never twice in a week on a child. The sequence is invariant and the whole point of it is chemical. Warmed nallennai gingelly oil is worked into the scalp and the length of the body and left to stand about one naazhigai so that it penetrates and lifts the day's dirt into itself; only then is the shikakai or poovanthikottai paste worked in, taking the oil and the soil with it in one operation, and because the saponin emulsifies rather than saponifies, enough of the oil film survives for the skin to stay supple instead of stripped. Around this core the Kongu household builds its observances: the eldest woman anoints the children first, the wash water is let out to the backyard drumstick and coconut rather than the street, and the day ends in the kitchen rather than in visiting. The Sangam and post-Sangam court registers preserve the same practice at royal scale in the bathing and anointing of kings and bards before audience, the neeraattu festival bath, and the gift of oil and cloth as paricil.",
        "summary_ta": "தமிழ் எண்ணெய்-நுரைக் குளியல் முறையின் சமூக, நாட்காட்டி ஒழுங்கு; இதில் சுத்திகரிப்புப் பொருளை அது நீக்கவேண்டிய எண்ணெயிலிருந்து பிரிக்க முடியாது. கொங்குநாட்டு வழக்கில் எண்ணெய் ஆடல் வாரத்தின் நாளுடன் பிணைக்கப்பட்டது: வீட்டுப் பெண்களுக்கு வெள்ளிக்கிழமை, ஆண்களுக்கு செவ்வாய் அல்லது சனி; இறப்புச் சடங்கு நாளிலோ விரத நாளிலோ கூடாது; குழந்தைக்கு வாரம் இருமுறை கூடாது. வரிசை மாறாதது, அதற்கான காரணம் முழுக்க வேதியியல் சார்ந்தது. சூடுபடுத்திய நல்லெண்ணெய் தலையிலும் உடல் முழுதும் தேய்க்கப்பட்டு ஒரு நாழிகை ஊறவிடப்படுகிறது; அப்போது அது உள்ளிறங்கி நாளின் அழுக்கைத் தன்னுள் இழுக்கிறது. பின்னரே சிகைக்காய் அல்லது பூவந்திக்கொட்டைக் குழம்பு தேய்க்கப்பட்டு எண்ணெயையும் அழுக்கையும் ஒரே செயலில் நீக்குகிறது; சப்போனின் சோப்பாக மாற்றாமல் கரைமப் பிரிப்பதால் தோல் வறண்டுபோகாமல் மென்மையாகவே இருக்கிறது. இதைச் சுற்றி வீட்டு நெறிகள் எழுகின்றன: மூத்த பெண்மணி முதலில் குழந்தைகளுக்கு எண்ணெய் வைப்பது, குளித்த நீரைத் தெருவில் விடாமல் கொல்லைப்புற முருங்கைக்கும் தென்னைக்கும் திருப்புவது, அந்நாளில் வெளியே செல்லாமல் இருப்பது. சங்க, சங்கம் மருவிய அரசவைப் பதிவுகளில் இதே முறை அரசர், பாணர் நீராட்டு, திருமுழுக்கு, பரிசிலாக எண்ணெயும் ஆடையும் வழங்கப்படுதல் எனும் வடிவில் பேணப்படுகிறது.",
        "sources": [
            "Pathupattu and Ettuthogai Passages on Royal Anointing and Neeraattu",
            "Kongu-Nadu Household Observance Testimony, Tiruchengode Taluk",
            "Tamil Lexicon, Madras University, Entries for Ennei-Aattal and Neeraattu"
        ],
        "content": "# Sangam Friday Oil-Anointing Rituals, Ennei-Aattal Ablutions & Royal Cleansing Canons\n\nThe Tamil botanical wash cannot be understood on its own, because it was never designed to clean a dry body. It was designed to remove **nallennai** (நல்லெண்ணெய்), and the ritual order around it is an order of operations.\n\n## 1. The Day\n\nIn Kongu-Nadu the **ennei-aattal** (எண்ணெய் ஆடல்) is fixed to the week, not taken at will:\n\n- **Friday** — the women of the house.\n- **Tuesday or Saturday** — the men.\n- **Never** on the day of a death-rite, during a fast, or twice in one week for a child.\n\nThe fixity is social as much as hygienic: an oil bath consumes a morning, needs hot water and a helper, and marks the day as domestic.\n\n## 2. The Sequence, and Why It Is Invariant\n\n1. **Oil first.** Warmed gingelly oil is worked into the crown, then down the whole body.\n2. **Stand about one naazhigai.** This is the step moderns skip and elders insist on. In the waiting, the oil penetrates and takes the day's dust, sweat salt and old sebum up into itself.\n3. **Then the paste.** Shikakai or soapnut paste is worked in and removes oil and soil together, in a single operation.\n4. **Rinse cold or tepid, never hot.**\n\nThe reason the order cannot be reversed is chemical. The oil is the *carrier*: soil that is lipid-bound comes away with the lipid. And because a saponin **emulsifies** rather than saponifying, it cannot consume the oil film the way an alkaline soap would — enough remains that the skin finishes supple rather than stripped. A soap wash of an oiled body gives the opposite result.\n\n## 3. The Household Order\n\nAround this core the house builds its observances. The eldest woman anoints the children first and herself last. The wash water, soapy with saponin, is run out to the backyard **murungai** drumstick and the coconut rather than into the street — a practice vindicated by the fact that dilute saponin liquor is a mild soil wetting agent and nematode suppressant. The day ends in the kitchen, not in visiting.\n\n## 4. At Royal Scale\n\nThe Sangam and post-Sangam court registers preserve the same grammar enlarged. A king and his bards are **oiled, bathed and robed before audience**; the **neeraattu** festival bath is a public anointing; and oil, bath powder and cloth together form a standard **paricil**, the patron's gift. The aatruppadai guide-poems in particular record the bard's reception as a bath and an anointing before a meal, which tells us that the oil-then-saponin sequence was already the courtly norm and not a late domestic invention.\n",
    },
    {
        "slug": "institution-tiruchengode-traditional-forest-soapnut-collectors-and-herbal-mandi-guilds",
        "file": "institution-tiruchengode-traditional-forest-soapnut-collectors-and-herbal-mandi-guilds.md",
        "category": "institution",
        "name_en": "Tiruchengode Traditional Forest Drupe Foragers and Ayurvedic Botanical Mandi Guilds",
        "name_ta": "திருச்செங்கோடு பாரம்பரிய காட்டு பூவந்தி சேகரிப்பாளர் குழுக்கள் மற்றும் மூலிகை மண்டி வணிகர்கள்",
        "era": "Medieval to Modern Era",
        "year_start": 850,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The two-tier institution that moves a soapnut drupe from the Kongu hillside to a city shelf. At the forest end are the headload foragers: Malayali hill households of the Kolli and Kalrayan ranges and Irula gatherers of the lower scrub, who work the lean dry months between Margazhi and Panguni under a collection permit issued by the Namakkal and Salem forest divisions against a per-headload royalty, with gathering rights parcelled out coupe by coupe through Village Forest Councils under joint forest management and marketed through the Adivasi multi-purpose cooperative societies which fix a floor price and are regularly undercut by advance-paying private agents. At the market end stands the botanical mandi: the commission houses of Tiruchengode and the Sankari fort crossing, where the lots are graded by pericarp sheen and residual seed count into first and second sorts, weighed into fifty-kilogram gunnies, and bulked onward through Salem and Erode to the drug bazaars and powder mills. The characteristic institutional tension is price: a forager carries the forest risk and the drying loss and is paid by the headload, while the grading sheen, the sack weight and the onward price are all set in the mandi, so the margin sits with the commission agent and the advance he has already made against next season's crop.",
        "summary_ta": "ஒரு பூவந்திக் காய் கொங்கு மலைச்சரிவிலிருந்து நகரக் கடை அலமாரிக்குச் செல்லும் இரு அடுக்கு அமைப்பு. காட்டுப் பகுதியில் தலைச்சுமைச் சேகரிப்பாளர்கள்: கொல்லிமலை, கல்ராயன் மலைவாழ் மலையாளி குடும்பங்களும், கீழ்ப் புதர்நிலத்து இருளர் சேகரிப்பாளர்களும். இவர்கள் மார்கழி முதல் பங்குனி வரையிலான பட்டினிக் காலத்தில், நாமக்கல், சேலம் வனக்கோட்டங்கள் வழங்கும் சேகரிப்பு அனுமதியின் கீழ் தலைச்சுமைக்கு ராயல்டி செலுத்தி வேலை செய்கின்றனர்; கூட்டு வன நிர்வாகத்தின் கீழ் ஊர் வனக் குழுக்கள் பகுதி பகுதியாக உரிமையைப் பகிர்ந்தளிக்கின்றன; பழங்குடியினர் பல்நோக்குக் கூட்டுறவுச் சங்கங்கள் தரை விலை நிர்ணயிக்கின்றன, ஆனால் முன்பணம் தரும் தனியார் முகவர்கள் அதைத் தொடர்ந்து குலைக்கின்றனர். சந்தைப் பகுதியில் மூலிகை மண்டி: திருச்செங்கோடு, சங்கரி கோட்டைச் சந்திப்பு தரகு நிறுவனங்கள், அங்கு தோட்டின் பளபளப்பு, எஞ்சிய விதை எண்ணிக்கை அடிப்படையில் முதல், இரண்டாம் தரமாகப் பிரித்து ஐம்பது கிலோ சாக்குகளில் நிறுத்து, சேலம், ஈரோடு வழியாக மருந்துக் கடைகளுக்கும் பொடி ஆலைகளுக்கும் அனுப்பப்படுகிறது. நிலைத்த முரண் விலையிலேயே உள்ளது: காட்டு ஆபத்தையும் உலர்த்தல் இழப்பையும் சுமப்பவர் சேகரிப்பாளர், ஆனால் தரம், எடை, விலை மூன்றும் மண்டியில் தீர்மானிக்கப்படுகின்றன.",
        "sources": [
            "Namakkal and Salem Forest Division Non-Timber Forest Produce Permit and Royalty Registers",
            "Tamil Nadu Adivasi Multi-Purpose Cooperative Society Procurement Records",
            "Tiruchengode and Sankari Commission Mandi Grading and Consignment Ledgers"
        ],
        "content": "# Tiruchengode Traditional Forest Drupe Foragers and Ayurvedic Botanical Mandi Guilds\n\nBetween the tree on the hillock and the powder on a city shelf there are exactly two institutions, and almost all of the value is created in the first and captured in the second.\n\n## 1. The Forest End — Headload Foragers\n\nThe gatherers are **Malayali hill households** of the **Kolli** and **Kalrayan** ranges and **Irula** families of the lower scrub. They work the drupe in the lean dry months from **Margazhi to Panguni**, when field labour is scarce and the soapnut is the only thing fruiting. Collection is by **headload** — swept from the litter floor, carried down in a gunny, spread to dry at home.\n\nThe legal frame has three parts:\n\n- a **collection permit** from the **Namakkal** or **Salem** forest division, against a **per-headload royalty**;\n- **coupe-by-coupe** allocation of gathering rights through **Village Forest Councils** under joint forest management;\n- marketing through the **Adivasi multi-purpose cooperative societies**, which declare a floor price.\n\nThe floor price is the weakest part of the structure, because it is routinely undercut by **private agents who pay in advance** — before the season, against the coming crop, at a discount the forager accepts because he needs the money in Margazhi and not in Chithirai.\n\n## 2. The Market End — The Botanical Mandi\n\nAt **Tiruchengode** and the **Sankari** fort crossing sit the commission houses. Their work is grading, weighing and bulking:\n\n| Operation | Criterion |\n|---|---|\n| Grading | Pericarp **sheen**, colour, residual **seed count**, freedom from mould |\n| Sorting | First sort for bath powder; second sort for scouring and detergent stock |\n| Packing | **Fifty-kilogram gunnies**, lot-marked |\n| Onward trade | Bulked through **Salem** and **Erode** to drug bazaars and powder mills |\n\n## 3. Where the Margin Sits\n\nThe structural tension is easy to state. The forager carries the forest risk, the walking, and the **drying loss** — the shell loses well over half its gathered weight in the sun. But the sheen that sets the grade, the scale that sets the weight, and the price that closes the lot are all in the mandi, and the advance has usually already been taken. Cooperative procurement was created precisely to break that, and it works in proportion to how early in the season it can actually pay.\n\n## 4. Why the Institution Survived\n\nIt survived because nothing replaced it. The tree is not cultivated in plantations, the fruiting window is short, the crop is scattered across commons and bunds, and only a resident household knows which trees bear. A supply chain of this shape cannot be industrialised from the top; it can only be bought from.\n",
    },
    {
        "slug": "place-tiruchengode-ancient-kongunadu-soapnut-haven",
        "file": "place-tiruchengode-ancient-kongunadu-soapnut-haven.md",
        "category": "place",
        "name_en": "Tiruchengode: Ancient Kongu-Nadu Soapnut, Shikakai & Botanical Saponin Haven",
        "name_ta": "திருச்செங்கோடு - பண்டைய கொங்குநாட்டு பூவந்திக்கொட்டை, சிகைக்காய் மற்றும் இயற்கை நுரைத் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The hill town of the botanical wash, at lat 11.3800 lng 77.8900 in Namakkal district of old Kongu-Nadu, in the Mullai dry-scrub register, where the red gravel plain breaks against the steep gneissic monadnock of Nagagiri, the serpent hill, climbed by its long flight of rock-cut steps to the Ardhanareeswarar sanctum and the Chengottu Velavar shrine. Its drainage goes north by the Thirumanimuthar to the Cauvery; Sankari fort and crossing lie east toward Salem, Erode lies west, and Namakkal south, which put the town on the hill road where the scrub country meets the plain and made it a market before it was anything else. Three things combine here and nowhere else in quite this way: granitic water-stressed thorn scrub on the hillocks that grows a thick-shelled high-saponin poovanthikottai drupe, a hard groundwater of three hundred to six hundred parts per million against which a non-ionic saponin outperforms any soap, and a weekly market plus commission mandi able to grade, bulk and send the cured pericarp onward. From this came the drupe drying yards of the Nagagiri foothills, the kal-chakku powder sheds behind the market, the shikakai and fenugreek blending trade, and the reputation of Tiruchengode as the saponin haven of the Kongu country.",
        "summary_ta": "அட்சரேகை 11.3800, தீர்க்கரேகை 77.8900 — பண்டைய கொங்குநாட்டின், இன்றைய நாமக்கல் மாவட்டத்தின், முல்லைத் திணை உலர் புதர்நிலத்தில் அமைந்த இயற்கை நுரைப் பொருட்களின் மலைநகரம். செம்மண் சரளைச் சமவெளி இங்கு நாககிரி எனும் செங்குத்தான நைஸ் பாறைக் குன்றில் முடிகிறது; பாறையில் வெட்டப்பட்ட நீண்ட படிக்கட்டு அர்த்தநாரீஸ்வரர் சன்னதிக்கும் செங்கோட்டு வேலவர் கோயிலுக்கும் ஏறுகிறது. இதன் வடிநீர் திருமணிமுத்தாறு வழியே காவிரியில் கலக்கிறது; கிழக்கே சேலம் நோக்கி சங்கரி கோட்டையும் சந்திப்பும், மேற்கே ஈரோடு, தெற்கே நாமக்கல் — புதர்நிலம் சமவெளியைச் சந்திக்கும் மலைப் பாதையில் இந்நகரம் அமைந்ததால் முதலில் ஒரு சந்தையாகவே உருவானது. மூன்று காரணிகள் இங்கு ஒருங்கே சேர்கின்றன: நீர்ப் பற்றாக்குறையான கருங்கல் புதர்நிலம் தரும் தடித்த தோடுடைய அதிக சப்போனின் பூவந்திக்கொட்டை; முந்நூறு முதல் அறுநூறு பிபிஎம் கடினத்தன்மை கொண்ட நிலத்தடி நீர், அதில் சோப்பைவிட மின்சுமையற்ற சப்போனின் சிறப்பாகச் செயல்படுதல்; தரம் பிரித்து மூட்டை கட்டி அனுப்பும் வாரச் சந்தையும் தரகு மண்டியும். இதனால் நாககிரி அடிவார உலர்த்தும் தளங்கள், சந்தைக்குப் பின்னுள்ள கல்சக்கு பொடி ஆலைகள், சிகைக்காய்-வெந்தயக் கலவைத் தொழில் உருவாகி, திருச்செங்கோடு கொங்கு நாட்டின் நுரைத் தளமாகப் பெயர் பெற்றது.",
        "sources": [
            "Namakkal District Gazetteer and Tiruchengode Taluk Revenue Records",
            "Geological Survey of India District Resource Map, Namakkal",
            "Tiruchengode Ardhanareeswarar Temple Chronicles and Kongu Chera Copper Plates"
        ],
        "content": "# Tiruchengode: Ancient Kongu-Nadu Soapnut, Shikakai & Botanical Saponin Haven\n\n**Tiruchengode** (திருச்செங்கோடு) stands at **lat 11.3800, lng 77.8900** in **Namakkal district**, in the old country of **Kongu-Nadu**, in the **Mullai** dry-scrub register of the Tamil landscape.\n\n## 1. The Site\n\nThe red gravel plain runs up to the town and then breaks against **Nagagiri** — the serpent hill — a steep gneissic monadnock standing abruptly over it, climbed by a long flight of rock-cut steps to the **Ardhanareeswarar** sanctum and the **Chengottu Velavar** shrine on the summit. The hill is the town's landmark for twenty miles in every direction across the scrub.\n\n## 2. Its Place on the Roads\n\nDrainage goes north by the **Thirumanimuthar** to the **Cauvery**. **Sankari** fort and crossing lie east toward **Salem**; **Erode** lies west; **Namakkal** south. The town sits where the hill road comes off the scrub country onto the plain, which is why it was a market before it was anything else, and why its market became a mandi.\n\n## 3. The Three-Fold Coincidence\n\nTiruchengode became the saponin haven of the Kongu country because three conditions meet here and rarely meet together:\n\n| Condition | Consequence |\n|---|---|\n| Granitic, water-stressed thorn scrub on the hillocks | A small, **thick-shelled, high-saponin** poovanthikottai drupe |\n| Hard groundwater, **300-600 ppm** | A **non-ionic** saponin outperforms any soap, which would scum |\n| Weekly market plus commission mandi | Capacity to **grade, bulk and forward** cured pericarp |\n\nThe first gives a superior raw material, the second gives the local population a standing reason to prefer it, and the third turns both into a trade.\n\n## 4. What Grew Out of It\n\nFrom that coincidence came the **drupe drying yards** on the sun-struck granite of the Nagagiri foothills; the **kal-chakku powder sheds** behind the weekly market; the **shikakai-and-fenugreek blending trade** with its weighed formulations and its graded pale powder; the **brass-paste** household formulation using pericarp, tamarind and husk ash; and the standing of Tiruchengode and Sankari as the places a drug-bazaar buyer in Salem or Erode expects his soapnut to come from.\n\n## 5. The Older Layers\n\nThe hill is old in the record. **Kongu Chera copper plates** and the temple's own chronicles attest the sanctum and its endowments, and Jain caverns on the slopes carry the earlier religious history of the hill. The soapnut trade is not documented at that depth — it is a trade of commons, bunds and headloads, which leaves no inscriptions — but it stands on the same two permanent facts the inscriptions stand on: this rock, and this rainfall.\n",
    },
    {
        "slug": "text-classical-tamil-manimekalai-and-sangam-corpus-on-herbal-hair-cleansing-concoctions",
        "file": "text-classical-tamil-manimekalai-and-sangam-corpus-on-herbal-hair-cleansing-concoctions.md",
        "category": "text",
        "name_en": "Classical Tamil Epics Manimekalai and Sangam Texts on Herbal Hair Lustration and Cleansing Saponins",
        "name_ta": "கூந்தல் மூலிகைக் குளியல் மற்றும் பூவந்தி நுரை குறித்த மணிமேகலை மற்றும் சங்க இலக்கியப் பதிவுகள்",
        "era": "Sangam to Post-Sangam Era",
        "year_start": -300,
        "year_end": 1000,
        "thinai": "mullai",
        "summary_en": "The literary dossier for the Tamil botanical wash, read as evidence rather than as poetry, and built on the texts that describe the act of cleansing rather than the perfumes that follow it. Sathanar's Buddhist epic Manimekalai is the keystone, because its heroine renounces exactly the apparatus the verses elsewhere celebrate, so the poem must itself list the oils, washing pastes and dressed tresses being given up, and its almshouse and mendicant scenes make washing a matter of discipline rather than ornament. Beside it stand the Pathupattu guide-poems Perumpanarruppadai, Pattinappalai and Porunarattruppadai, where the bard arriving at a patron's house is oiled, washed and fed in a fixed order that preserves the oil-then-saponin sequence in a datable source; the akam anthologies Nattrinai, Kurunthogai, Ainkurunuru and Akananuru, whose heroines wash and dry heavy hair at the well and the river in verses that register water, washing and drying time as realities of the dry Mullai and Kurinji country; and Tiruthakka Thevar's Civaka Cintamani, which carries the same bathing vocabulary into the Jain court epic. Read together they establish that the wash was a compound of oil, pounded saponin pod and shell, and water, and that it was socially graded by who poured, who dressed and who waited.",
        "summary_ta": "தமிழ் மூலிகைக் குளியலுக்கான இலக்கியச் சான்றுத் தொகுப்பு; கவிதையாக அன்றி ஆவணமாக வாசிக்கப்படுவது, மணமூட்டலை அன்றி கழுவும் செயலையே விவரிக்கும் நூல்களைச் சார்ந்தது. சாத்தனாரின் பௌத்த காப்பியமான மணிமேகலை இதன் அடிக்கல்; ஏனெனில் அதன் தலைவி பிற பாடல்கள் புகழும் அதே ஒப்பனைச் சாதனங்களைத் துறப்பதால், துறக்கப்படும் எண்ணெய், கழுவுங் குழம்பு, அலங்கரித்த கூந்தல் ஆகியவற்றை அந்நூலே பட்டியலிட வேண்டியிருக்கிறது; அதன் அமுதசுரபி, துறவு காட்சிகள் குளியலை அலங்காரமாக அன்றி ஒழுக்கமாக நிறுத்துகின்றன. அதனோடு பத்துப்பாட்டின் பெரும்பாணாற்றுப்படை, பட்டினப்பாலை, பொருநராற்றுப்படை — பாணன் புரவலன் இல்லத்தில் எண்ணெய் தேய்த்து, நீராட்டி, உண்பிக்கப்படும் மாறாத வரிசை, அதாவது எண்ணெய்-பின் நுரை என்ற ஒழுங்கு, காலமறியத்தக்க மூலத்தில் பதிவாகிறது; நற்றிணை, குறுந்தொகை, ஐங்குறுநூறு, அகநானூறு அகப்பாடல்களில் தலைவியர் கிணற்றிலும் ஆற்றிலும் அடர்ந்த கூந்தலைக் கழுவி உலர்த்துவது, உலர் முல்லை, குறிஞ்சி நிலத்தின் நீர், நேர யதார்த்தமாகவே பதிவாகிறது; திருத்தக்க தேவரின் சீவக சிந்தாமணி இதே சொல்வழக்கைச் சமண அரசவைக் காப்பியத்திற்கு எடுத்துச் செல்கிறது.",
        "sources": [
            "Manimekalai Critical Edition with Commentary, Sathanar",
            "Pathupattu Critical Edition, Perumpanarruppadai and Pattinappalai",
            "Tamil Lexicon, Madras University, Entries for Koonthal, Kuzhal and Neeraattu"
        ],
        "content": "# Classical Tamil Epics Manimekalai and Sangam Texts on Herbal Hair Lustration and Cleansing Saponins\n\nThis dossier reads the classical corpus as **evidence for a washing technology**, which means selecting for texts that describe the act of cleansing rather than the perfumes and garlands that follow it.\n\n## 1. Manimekalai as the Keystone\n\n**Sathanar's Manimekalai** (மணிமேகலை) is the most useful single source, for a structural reason. Its heroine, daughter of a courtesan line, **renounces** precisely the apparatus that other poems celebrate — so the epic is obliged to enumerate what is being given up: the oils, the washing pastes, the dressed and ornamented tresses. A poem of renunciation is a better inventory than a poem of praise. Its almshouse and mendicant episodes then reposition washing itself as **discipline** rather than ornament: cleanliness kept with the plainest means, without perfume or attendant.\n\n## 2. The Guide-Poems and the Order of Operations\n\nThe **Pathupattu** aatruppadai poems — **Perumpanarruppadai**, **Pattinappalai**, **Porunarattruppadai** — are the technical witnesses. A bard arriving at a patron's house is received in a **fixed order**: anointed with oil, bathed, then clothed and fed. That order is the same order a Kongu household keeps today, oil before saponin, and its appearance in a datable classical source is what lets the sequence be called ancient rather than merely traditional.\n\n## 3. The Akam Anthologies as Hydrological Record\n\n**Nattrinai**, **Kurunthogai**, **Ainkurunuru** and **Akananuru** supply something no treatise does: heroines washing and drying **heavy hair** at the well and the river, in a dry country. The verses register water as scarce, washing as an event that must be planned, and **drying time** as long enough to structure an afternoon. For the Mullai and Kurinji landscapes this is direct testimony about the cost of a wash.\n\n## 4. The Court Epic\n\n**Tiruthakka Thevar's Civaka Cintamani** carries the same bathing and anointing vocabulary forward into the Jain court epic, confirming that the lexicon of oil, pounded pod, foam and dressed hair persisted across sect and century rather than belonging to one tradition.\n\n## 5. What the Corpus Establishes\n\nRead together the texts establish three things:\n\n1. The wash was a **compound** — oil, pounded saponin pod and shell, water — and not a single substance.\n2. The **sequence** oil-then-saponin is classical and invariant.\n3. The wash was **socially graded**: who pours, who dresses the hair, and who waits are all legible in the verses, which makes bathing a record of household rank as much as of hygiene.\n",
    }
]


EDGES = [
    [
        "technology-soapnut-pericarp-deseeding-sun-drying-and-saponin-extraction",
        "produces",
        "artifact-stone-mortar-ground-poovanthikottai-and-fragrant-shikakai-culinary-cleaners",
        "material_culture",
        "Classical to Modern Era",
        "Cold-drawn liquor from solar-cured deseeded pericarp is pounded in the ural into poovanthi sattru and the Kongu brass paste",
        "Household Inventories, Tiruchengode Taluk"
    ],
    [
        "technology-soapnut-pericarp-deseeding-sun-drying-and-saponin-extraction",
        "applies_concept",
        "concept-triterpenoid-saponin-micellar-cleansing-and-lipid-emulsification-physics",
        "material_culture",
        "Ancient to Modern Era",
        "Deseeding and cold extraction are the correct operating regime for a non-ionic glycoside that hydrolyses with heat",
        "Colloid Chemistry Analysis"
    ],
    [
        "technology-soapnut-pericarp-deseeding-sun-drying-and-saponin-extraction",
        "uses_tool",
        "artifact-perforated-brass-cleansing-strainers-and-earthenware-foaming-pots",
        "material_culture",
        "Classical to Modern Era",
        "The overnight cold macerate is steeped in the unglazed chatti and passed through the untinned brass vadikatti",
        "Washing-Corner Practice Testimony"
    ],
    [
        "technology-shikakai-pod-roasting-herbal-powder-pulverization-and-oil-bath-scrub",
        "produces",
        "artifact-stone-mortar-ground-poovanthikottai-and-fragrant-shikakai-culinary-cleaners",
        "material_culture",
        "Classical to Modern Era",
        "Par-roasting, kal-chakku milling and silk-sieve grading yield the padi-measured bath powder and the coarse scouring fraction",
        "Sankari Mandi Powder Grading Ledgers"
    ],
    [
        "technology-shikakai-pod-roasting-herbal-powder-pulverization-and-oil-bath-scrub",
        "applies_concept",
        "concept-sangam-ennei-aattal-sesame-oil-anointing-and-shikakai-ablution-rituals",
        "material_culture",
        "Sangam to Modern Era",
        "The compounded fenugreek blend exists because the powder is worked into an already oiled scalp, never a dry one",
        "Kongu Household Observance Testimony"
    ],
    [
        "concept-tiruchengode-granitic-dry-deciduous-scrub-and-sapindus-emarginatus-terroir",
        "supplies",
        "technology-soapnut-pericarp-deseeding-sun-drying-and-saponin-extraction",
        "material_culture",
        "Ancient to Modern Era",
        "Water-stressed hillock trees on shallow gravel over gneiss set the thick-shelled high-saponin drupe the drying yards want",
        "Agro-Ecological Field Surveys"
    ],
    [
        "concept-tiruchengode-granitic-dry-deciduous-scrub-and-sapindus-emarginatus-terroir",
        "located_in",
        "place-tiruchengode-ancient-kongunadu-soapnut-haven",
        "material_culture",
        "Prehistoric to Modern Era",
        "The charnockite scrub, the Nagagiri inselberg and the Thirumanimuthar drainage are the setting of the haven town",
        "Geological Survey District Resource Map"
    ],
    [
        "institution-tiruchengode-traditional-forest-soapnut-collectors-and-herbal-mandi-guilds",
        "located_in",
        "place-tiruchengode-ancient-kongunadu-soapnut-haven",
        "material_culture",
        "Medieval to Modern Era",
        "Headload forager networks, cooperative procurement and the commission mandi are all based at Tiruchengode and Sankari",
        "Gazetteer and Mandi Records"
    ],
    [
        "institution-tiruchengode-traditional-forest-soapnut-collectors-and-herbal-mandi-guilds",
        "uses_tool",
        "technology-shikakai-pod-roasting-herbal-powder-pulverization-and-oil-bath-scrub",
        "material_culture",
        "Medieval to Modern Era",
        "The mandi's powder sheds par-roast, mill and blend the graded lots the foragers bring down from the scrub",
        "Commission Mandi Consignment Ledgers"
    ],
    [
        "text-classical-tamil-manimekalai-and-sangam-corpus-on-herbal-hair-cleansing-concoctions",
        "documents",
        "concept-sangam-ennei-aattal-sesame-oil-anointing-and-shikakai-ablution-rituals",
        "material_culture",
        "Sangam to Post-Sangam Era",
        "Manimekalai's renunciation inventory and the guide-poem reception order preserve the classical oil-then-saponin sequence",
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
