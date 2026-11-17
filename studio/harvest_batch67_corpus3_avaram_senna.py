#!/usr/bin/env python3
"""
Harvester: Batch 67 Corpus 3 - Avaram Senna Auriculata Tannery, Botanical Skin Therapeutics & Palar Leather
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
        "slug": "technology-avaram-bark-extraction-vegetable-tanning-and-collagen-crosslinking",
        "file": "technology-avaram-bark-extraction-vegetable-tanning-and-collagen-crosslinking.md",
        "category": "technology",
        "name_en": "Avaram Bark Extraction, Vegetable Tanning & Collagen-Crosslinking Technology",
        "name_ta": "ஆவாரம்பட்டை சாறெடுத்தல், தாவரத் தோல் பதனிடுதல் மற்றும் கொலாஜன் பிணைப்புத் தொழில்நுட்பம்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Tannery process built on the bark of wild Senna auriculata (Avaram) shrubs: stripping mature bark from scrub-jungle bushes, sun-drying and crushing it under stone rollers, leaching the condensed tannins with water in wooden or masonry leach pits, soaking limed and dehaired pelts through a counter-current series of liquor vats from weak spent liquor to strong fresh liquor, and precipitating polyphenol-collagen crosslinks that convert perishable raw hides into pale, supple, light-fast vegetable-tanned East India (E.I.) leather.",
        "summary_ta": "காட்டு ஆவாரம் (சென்னா ஆரிகுலேட்டா) புதர்களின் பட்டையைக் கொண்டு தோல் பதனிடும் முறை: முதிர்ந்த பட்டையை உரித்து, வெயிலில் உலர்த்தி, கல் உருளையால் நொறுக்கி, மர அல்லது செங்கல் ஊறல் குழிகளில் நீரால் டானினைக் கசியச் செய்து, சுண்ணாம்பிட்டு மயிர் நீக்கிய தோல்களை வலுக்குறைந்த பழைய சாற்றிலிருந்து வலுவான புதிய சாறு வரை எதிரோட்டத் தொட்டி வரிசையில் ஊறவைத்து, பாலிபினால்-கொலாஜன் பிணைப்பால் அழுகும் பச்சைத் தோலை வெளிர் நிற, மென்மையான, ஒளி தாங்கும் தாவரப் பதனத் தோலாக மாற்றும் தொழில்நுட்பம்.",
        "sources": [
            "Chatterton, A., Monograph on Tanning and Working in Leather in the Madras Presidency (1904)",
            "Central Leather Research Institute (CLRI), Vegetable Tanning Materials of India",
            "North Arcot District Manual (Cox, 1881)"
        ],
        "content": "# Avaram Bark Extraction, Vegetable Tanning & Collagen-Crosslinking Technology\n\nFor centuries the tanneries of the Madras Presidency depended on one humble shrub: **Avaram** (ஆவாரம், *Senna auriculata*, syn. *Cassia auriculata*), whose bark yields 18 to 22 percent tannin. The leather it produced, sold in London as **East India (E.I.) tanned kips**, was the backbone of the colonial leather trade.\n\n### 1. Bark Stripping (*பட்டை உரித்தல்*)\n- Gatherers of the Irular and Lambadi communities cut **mature stems of wild avaram** in the dry scrub and peel the reddish-brown bark with billhooks. The bark is bundled, sun-dried and carted to the tannery towns.\n- At the yard the dried bark is **crushed under granite edge-runner rollers** drawn by bullocks into a coarse powder (*pattai podi*).\n\n### 2. Leaching the Tannin (*சாறு எடுத்தல்*)\n- The powder is packed into **wooden or brick-masonry leach pits** and steeped in water. The infusion is drawn off and passed through fresher bark so the liquor strengthens step by step.\n\n### 3. Counter-Current Liquor Vats (*எதிரோட்ட ஊறல்*)\n- Hides are first **limed** and **dehaired** with the crescent knife, then delimed. They enter the weakest, oldest liquor first and advance pit by pit to the strongest fresh liquor over three to six weeks, so tannin penetrates without case-hardening the grain.\n\n### 4. Crosslinking into Leather\n- Inside the hide, **polyphenols bind the collagen fibres** by hydrogen bonds, raising shrinkage temperature and fixing the fibre network. The result is **pale, cream-buff, supple and light-fast** leather.\n"
    },
    {
        "slug": "technology-avaram-poo-golden-blossom-drying-decoction-and-skin-formulation",
        "file": "technology-avaram-poo-golden-blossom-drying-decoction-and-skin-formulation.md",
        "category": "technology",
        "name_en": "Avaram Poo Golden Blossom Drying, Decoction & Skin Formulation Technology",
        "name_ta": "பொன்னாவரைப் பூ உலர்த்தல், குடிநீர் கஷாயம் மற்றும் சரும மூலிகைக் கலவைத் தொழில்நுட்பம்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Household and Siddha pharmacy craft built on the brilliant yellow flowers of Senna auriculata (Avarampoo): plucking the golden inflorescences at dawn while dew-fresh, shade-drying them on mats to preserve delicate flavonoid glycosides and colour, boiling dried petals into Avarampoo Kashayam decoction and herbal tea for blood-sugar regulation, and micro-grinding the flowers with wild turmeric (Kasthuri Manjal), green gram (Pasi Payaru) and vetiver into the cooling bath and skin powder Nalangu Maavu.",
        "summary_ta": "சென்னா ஆரிகுலேட்டாவின் பொன்மஞ்சள் பூக்களைக் கொண்டு வீட்டு மற்றும் சித்த மருந்துக் கலை: பனிபடிந்த விடியலில் பொன்னிறப் பூங்கொத்துகளைப் பறித்து, ஃபிளேவனாய்டு கிளைக்கோசைடுகளும் நிறமும் கெடாமல் பாயில் நிழலில் உலர்த்தி, காய்ந்த இதழ்களை இரத்தச் சர்க்கரைக் கட்டுப்பாட்டுக்கான ஆவாரம்பூக் குடிநீர் கஷாயமாகவும் மூலிகைத் தேநீராகவும் காய்ச்சி, கஸ்தூரி மஞ்சள், பாசிப்பயறு, வெட்டிவேர் ஆகியவற்றுடன் நுண்ணிதாக அரைத்து குளிர்ச்சி தரும் நலங்கு மாவு குளியல் பொடியாக்கும் தொழில்நுட்பம்.",
        "sources": [
            "Murugesa Mudaliar, K. S., Gunapadam Mooligai Vaguppu (1936)",
            "Siddha Formulary of India, Part I",
            "Tamil Nadu Household Herbal Traditions (oral)"
        ],
        "content": "# Avaram Poo Golden Blossom Drying, Decoction & Skin Formulation Technology\n\nThe **Avarampoo** (ஆவாரம்பூ), the golden flower of *Senna auriculata*, is gathered, dried and compounded in Tamil homes as tea, decoction and beauty powder.\n\n### 1. Dawn Harvest (*விடியல் பறிப்பு*)\n- Women and children pluck the **bright yellow racemes at dawn**, when the petals are dew-cool and fully open, before the noon sun bleaches them.\n\n### 2. Shade-Drying (*நிழல் உலர்த்தல்*)\n- Flowers are spread thin on **palm-leaf mats in shade** and turned daily for five to seven days. Direct sun destroys the **flavonoid glycosides** and turns the gold to brown; shade-dried petals keep their colour and aroma for a year.\n\n### 3. Avarampoo Kashayam and Tea (*ஆவாரம்பூக் குடிநீர்*)\n- A handful of dried petals is simmered in water reduced to a quarter, sometimes with **cumin, dry ginger and palm jaggery**, and drunk warm each morning to regulate **blood sugar** and quench excessive thirst and urination.\n- Petal powder steeped as **Avarampoo tea** is a common diabetic household drink today.\n\n### 4. Nalangu Maavu Skin Powder (*நலங்கு மாவு*)\n- Dried flowers are **micro-ground** on a granite ammi with **Kasthuri Manjal** (wild turmeric), **Pasi Payaru** (green gram), vetiver and rose petals into a fine cooling bath powder used in place of soap to brighten complexion and cool the skin.\n"
    },
    {
        "slug": "artifact-tanned-morocco-calf-hides-leather-aprons-and-tanning-vats",
        "file": "artifact-tanned-morocco-calf-hides-leather-aprons-and-tanning-vats.md",
        "category": "artifact",
        "name_en": "Tanned Morocco Calf Hides, Leather Aprons & Tanning Vats",
        "name_ta": "பதனிடப்பட்ட கன்றுத் தோல், தோல் கவச ஆடைகள் மற்றும் பதனிடும் தொட்டிகள்",
        "era": "Medieval to Modern Era",
        "year_start": 1200,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Material culture of the Madras vegetable tannery: export-grade avaram-tanned Madras calfskins and goatskin Morocco leathers prized in London and Europe for their pale cream colour, fine tight grain and velvety drape for bookbinding, gloves and shoe uppers; heavy tanned-leather work aprons worn by tanners; and the artisan toolkit of crescent-bladed fleshing knives (Uravu Kathi), blunt slickers, wooden fleshing beams and deep brickwork soaking vats.",
        "summary_ta": "மெட்ராஸ் தாவரத் தோல் பதனிடும் தொழிலின் பொருள்சார் பண்பாடு: வெளிர் கிரீம் நிறம், நுண்ணிய அடர்த்தியான மேற்பரப்பு, மென்மையான வழுவழுப்பு ஆகியவற்றிற்காக லண்டனிலும் ஐரோப்பாவிலும் புத்தகக் கட்டு, கையுறை, காலணிகளுக்குப் போற்றப்பட்ட ஏற்றுமதித் தர ஆவாரம் பதனக் கன்றுத் தோலும் ஆட்டுத்தோல் மொராக்கோவும்; தொழிலாளர் அணியும் கனமான தோல் கவச ஆடைகள்; பிறை வடிவ உரவுக் கத்தி, மழுங்கிய தேய்ப்புக் கருவி, மரச் சதைநீக்கு உருளைக் கட்டை, ஆழமான செங்கல் ஊறல் தொட்டிகள்.",
        "sources": [
            "Chatterton, A., Monograph on Tanning and Working in Leather in the Madras Presidency (1904)",
            "Board of Trade Returns, East India Tanned Kips and Skins",
            "Ranipet and Ambur Tannery Field Documentation"
        ],
        "content": "# Tanned Morocco Calf Hides, Leather Aprons & Tanning Vats\n\n### 1. Madras Calfskins and Morocco Goatskins\n- **Madras calf** and **East India goat Morocco** were shipped from Madras port in bales to London leather auctions. Avaram tanning gave them a **pale cream to buff colour**, a **fine tight grain** and a **velvety drape**, so European finishers could dye them any shade.\n- They were used for **bookbinding**, ladies' gloves, purses and fine shoe uppers.\n\n### 2. Tanner's Leather Apron (*தோல் கவசம்*)\n- Workers at the pits wear a **thick tanned-leather apron** reaching the shins, protecting body and clothes from lime and liquor.\n\n### 3. The Tanner's Toolkit\n- **Uravu Kathi** (உரவுக் கத்தி): a **two-handled crescent-bladed fleshing knife** drawn over the hide to scrape away flesh and fat.\n- **Slickers** of blunt stone or brass to set out the grain and squeeze out water.\n- A sloping **wooden fleshing beam** over which the hide is draped.\n\n### 4. Brickwork Soaking Vats (*ஊறல் தொட்டி*)\n- **Deep rectangular brick-and-lime vats** sunk into the ground in long rows hold lime, bark liquor and wash water, each about 1.5 to 2 m deep.\n"
    },
    {
        "slug": "artifact-avaram-herbal-powder-kashayam-infusion-pots-and-cooling-pastes",
        "file": "artifact-avaram-herbal-powder-kashayam-infusion-pots-and-cooling-pastes.md",
        "category": "artifact",
        "name_en": "Avaram Herbal Powder, Kashayam Infusion Pots & Cooling Pastes",
        "name_ta": "ஆவாரம் மூலிகைப் பொடி, கஷாய மண்பானைகள் மற்றும் குளிர்ச்சிப் பூச்சுகள்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Objects of the avaram herbal household: dried golden flower petals and petal powder packed in porous woven palmyra-leaf pouches (Panai Olai Pai) that let the herb breathe; round-bellied earthenware decoction pots (Maruthuva Paanai) for slow simmering over a low wood fire; and soothing topical pastes of avaram flower blended with sandalwood (Santhanam) and rose water, smeared on the body to cure body odour, prickly heat (Verkuru) and summer rashes.",
        "summary_ta": "ஆவாரம் மூலிகை இல்லப் பொருட்கள்: மூலிகை சுவாசிக்கும் வகையில் துளையுள்ள பனையோலைப் பைகளில் அடைக்கப்பட்ட காய்ந்த பொன்னிற இதழ்களும் பொடியும்; மெல்லிய விறகுத் தீயில் மெதுவாகக் காய்ச்ச உருண்டை வயிற்று மருத்துவ மண்பானைகள்; உடல் நாற்றம், வேர்க்குரு, கோடைச் சொறி ஆகியவற்றைப் போக்க சந்தனம், பன்னீருடன் கலந்து பூசப்படும் ஆவாரம்பூக் குளிர்ச்சிப் பூச்சுகள்.",
        "sources": [
            "Gunapadam Mooligai Vaguppu (Murugesa Mudaliar)",
            "Tamil Nadu Village Pottery Surveys",
            "Siddha Household Remedies (oral tradition)"
        ],
        "content": "# Avaram Herbal Powder, Kashayam Infusion Pots & Cooling Pastes\n\n### 1. Palmyra-Leaf Pouches (*பனையோலைப் பை*)\n- Dried avaram petals and **sieved flower powder** are packed in small **porous woven palmyra-leaf pouches** hung near the hearth. The weave lets moisture escape so the herb does not mould, unlike sealed jars.\n\n### 2. Maruthuva Paanai Decoction Pots (*மருத்துவப் பானை*)\n- Village potters throw **round-bellied, narrow-necked earthenware pots** reserved only for medicine. The porous clay is believed to soften the bitterness of the herbs.\n- The **kashayam** is simmered for hours over a **low wood or cow-dung fire**, reduced from eight measures to two, then strained through cotton.\n\n### 3. Cooling Pastes (*குளிர்ச்சிப் பூச்சு*)\n- Fresh or dried avaram flowers are ground on the stone ammi with **sandalwood paste** (*Santhanam*) and **rose water** (*Panneer*) into a fragrant yellow paste.\n- It is smeared on the body before bathing to **cure body odour**, **prickly heat** (*Verkuru*) and heat boils in the scorching Tamil summer.\n"
    },
    {
        "slug": "concept-polyphenolic-condensed-tannin-chemistry-and-microbial-rot-inhibition",
        "file": "concept-polyphenolic-condensed-tannin-chemistry-and-microbial-rot-inhibition.md",
        "category": "concept",
        "name_en": "Polyphenolic Condensed Tannin Chemistry & Microbial Rot Inhibition",
        "name_ta": "பாலிபினால் செறிவூட்டப்பட்ட டானின் வேதியியல் மற்றும் நுண்ணுயிர் அழுகல் தடுப்பு",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Biochemistry of the proanthocyanidins and catechol-type condensed tannins in Senna auriculata bark: multiple phenolic hydroxyl groups forming hydrogen bonds and hydrophobic interactions with the peptide backbone and lysine, arginine and hydroxyproline residues of hide collagen; tannin molecules binding and denaturing the proteases and collagenases secreted by putrefying bacteria; and the resulting skin matrix that is immune to microbial putrefaction, water-resistant and non-biodegradable under normal use.",
        "summary_ta": "ஆவாரம்பட்டையில் உள்ள புரோஆந்தோசயனிடின்கள் மற்றும் கேட்டகால் வகைச் செறிவூட்டப்பட்ட டானின்களின் உயிர்வேதியியல்: பல பினாலிக் ஹைட்ராக்சில் குழுக்கள் கொலாஜனின் பெப்டைடு முதுகெலும்புடனும் லைசின், ஆர்ஜினின், ஹைட்ராக்சிபுரோலின் எச்சங்களுடனும் ஹைட்ரஜன் பிணைப்பும் நீர்வெறுப்பு இடைவினையும் கொள்தல்; அழுகச் செய்யும் பாக்டீரியாக்கள் சுரக்கும் புரோட்டியேஸ் மற்றும் கொலாஜனேஸ் நொதிகளை டானின் பிணைத்துச் செயலிழக்கச் செய்தல்; இதனால் தோல் அமைப்பு நுண்ணுயிர் அழுகலுக்கு அப்பாற்பட்டதாக மாறுதல்.",
        "sources": [
            "Haslam, E., Practical Polyphenolics: From Structure to Molecular Recognition (1998)",
            "Covington, A. D., Tanning Chemistry: The Science of Leather (2009)",
            "CLRI Research Reports on Cassia auriculata Tannins"
        ],
        "content": "# Polyphenolic Condensed Tannin Chemistry & Microbial Rot Inhibition\n\n### 1. What Avaram Tannin Is\n- Avaram bark contains **condensed tannins** (proanthocyanidins): chains of **flavan-3-ol units** such as catechin and epicatechin, joined by carbon-carbon bonds. Their **catechol rings** carry two adjacent hydroxyl groups, the active sites of tanning.\n- Being condensed rather than hydrolysable, they are not broken down by acid or enzymes.\n\n### 2. Binding Collagen\n- Each tannin molecule bridges collagen chains through **multipoint hydrogen bonds** to peptide carbonyls and to the side chains of **lysine, arginine and hydroxyproline**, reinforced by **hydrophobic stacking** against proline rings.\n- This fills and locks the fibre network, raising the **shrinkage temperature** from about 60 C in raw hide to 80 to 85 C.\n\n### 3. Rot Inhibition (*அழுகல் தடுப்பு*)\n- Putrefying bacteria digest skin with secreted **proteases and collagenases**. Tannins **precipitate and denature these enzymes**, and the tanned fibres no longer present recognisable cleavage sites.\n- Tannins also chelate iron and disrupt bacterial membranes, so the skin matrix becomes **immune to putrefaction**.\n"
    },
    {
        "slug": "concept-siddha-madhumegam-sugar-metabolism-regulation-and-cooling-kayakalpam",
        "file": "concept-siddha-madhumegam-sugar-metabolism-regulation-and-cooling-kayakalpam.md",
        "category": "concept",
        "name_en": "Siddha Madhumegam Sugar Metabolism Regulation & Cooling Kayakalpam",
        "name_ta": "சித்த மருத்துவ மதுமேகம் சர்க்கரை சமநிலை மற்றும் உடல் குளிர்ச்சி காயகற்பத் தத்துவம்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Pharmacological basis of Avaram flower, leaf and seed preparations in managing polyuria and diabetes mellitus (Madhumegam, honey-urine disease, one of the twenty Megam urinary disorders) in classical Siddha canons: alpha-glucosidase and alpha-amylase inhibition slowing intestinal glucose absorption, antioxidant flavonoids protecting pancreatic beta cells from oxidative stress, lowered fasting blood glucose in animal studies, and the constitutional cooling of aggravated Pitham humour that places avaram among rejuvenating Kayakalpa herbs.",
        "summary_ta": "பாரம்பரிய சித்த நூல்களில் இருபது மேக நோய்களில் ஒன்றான மதுமேகம் எனும் நீரிழிவு மற்றும் அதிமூத்திரத்தைக் கட்டுப்படுத்துவதில் ஆவாரம் பூ, இலை, விதை மருந்துகளின் மருந்தியல் அடிப்படை: ஆல்ஃபா-குளுக்கோசிடேஸ், ஆல்ஃபா-அமைலேஸ் நொதித் தடுப்பால் குடலில் சர்க்கரை உறிஞ்சுதல் குறைதல், ஆக்ஸிஜனேற்ற எதிர்ப்பு ஃபிளேவனாய்டுகள் கணைய பீட்டா செல்களைக் காத்தல், உயர்ந்த பித்தத்தைத் தணித்து உடலைக் குளிர்விப்பதால் காயகற்ப மூலிகைகளில் ஆவாரம் இடம்பெறுதல்.",
        "sources": [
            "Kuppusamy Muthaliar, K. N., Siddha Maruthuvam (Pothu)",
            "Pari, L. and Latha, M., Antidiabetic effect of Cassia auriculata flowers, Singapore Medical Journal (2002)",
            "Theraiyar Yamaga Venba"
        ],
        "content": "# Siddha Madhumegam Sugar Metabolism Regulation & Cooling Kayakalpam\n\n### 1. Madhumegam in the Siddha Canon\n- Siddha medicine classifies **twenty Megam** (urinary) disorders. **Madhumegam** (மதுமேகம், honey-urine) is marked by **sweet, copious urine (polyuria)**, unquenchable thirst, wasting and burning of hands and feet, matching **diabetes mellitus**.\n- Avaram flower, leaf, bark and seed together form **Avarai Panchaangam**, a prime remedy for Madhumegam.\n\n### 2. Modern Pharmacology\n- Flower extracts **inhibit intestinal alpha-glucosidase and alpha-amylase**, slowing breakdown of starch into glucose and flattening post-meal blood-sugar spikes.\n- Rich **flavonoids and polyphenols** scavenge free radicals and **protect pancreatic beta cells** from oxidative damage; rodent studies report lowered fasting glucose and improved insulin and lipid profiles.\n\n### 3. Cooling and Kayakalpam (*குளிர்ச்சி காயகற்பம்*)\n- Avaram is **seetha veeriyam** (cooling potency). It pacifies aggravated **Pitham** (heat humour), relieving burning urination, heat and dryness of skin.\n- Because it restores the body and delays decay it is honoured among **Kayakalpa** rejuvenative herbs.\n"
    },
    {
        "slug": "concept-mullai-scrub-jungle-botany-and-golden-avaram-phenology-in-arid-tracts",
        "file": "concept-mullai-scrub-jungle-botany-and-golden-avaram-phenology-in-arid-tracts.md",
        "category": "concept",
        "name_en": "Mullai Scrub-Jungle Botany & Golden Avaram Phenology in Arid Tracts",
        "name_ta": "முல்லை முட்புதர்க் காட்டுத் தாவரவியல் மற்றும் வறண்ட நில பொன்னாவரை மலரியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Ecology of Senna auriculata (family Caesalpiniaceae / Fabaceae) as a pioneer shrub of the Mullai pastoral landscape: thriving on drought-prone dry deciduous thorn scrub, laterite and red gravel wastelands and roadside fallows; deep taproots reaching low water tables; root associations enriching poor soil with nitrogen; compound pinnate leaves with ear-shaped stipules that fold at noon; and continuous, profuse almost year-round flowering that lights up the arid wilderness like scattered gold.",
        "summary_ta": "முல்லைநில மேய்ச்சல் நிலத்தின் முன்னோடிப் புதராக சென்னா ஆரிகுலேட்டாவின் (சீசல்பினியேசி / ஃபேபேசி) சூழலியல்: வறட்சி மிகுந்த உலர் இலையுதிர் முட்புதர்க் காடுகள், செம்பரல் தரிசு நிலங்கள், சாலையோர வெளிகளில் செழித்து வளர்தல்; தாழ்ந்த நிலத்தடி நீரை எட்டும் ஆழ்ந்த ஆணிவேர்; மண்ணில் நைட்ரஜனைச் செறிவூட்டும் வேர்முடிச்சுகள்; காது வடிவ இலையடிச் செதில்களுடன் நண்பகலில் மடியும் கூட்டிலைகள்; ஆண்டு முழுவதும் இடைவிடாது பூத்து வறண்ட காட்டைச் சிதறிய பொன்போல் ஒளிரச் செய்தல்.",
        "sources": [
            "Gamble, J. S., Flora of the Presidency of Madras (1918)",
            "Champion, H. G. and Seth, S. K., A Revised Survey of the Forest Types of India (1968)",
            "Kuruntokai (Mullai poems)"
        ],
        "content": "# Mullai Scrub-Jungle Botany & Golden Avaram Phenology in Arid Tracts\n\n### 1. The Plant\n- **Senna auriculata** (Caesalpiniaceae, now within Fabaceae) is a much-branched shrub 1 to 3 m tall. Its name *auriculata* refers to the large **ear-shaped (auricle) stipules** at each leaf base. The **pinnate leaves** of 8 to 12 pairs of leaflets fold together in the noon heat to cut water loss.\n\n### 2. Habitat in the Dry Tracts\n- It colonises **southern tropical dry thorn scrub** and dry deciduous forest margins, **laterite and red gravel wastelands**, tank bunds, railway embankments and fallow fields across the Deccan and Tamil plains, where rain falls under 900 mm.\n- A **deep taproot** reaches low water tables and survives months of drought; root associations add **nitrogen** to impoverished soils, and goats avoid its bitter foliage.\n\n### 3. Golden Phenology (*பொன்னாவரை மலரியல்*)\n- Avaram blooms **continuously and profusely almost all year**, peaking after the north-east monsoon. Large **cup-shaped bright yellow flowers** in terminal racemes make whole hillsides glow like **scattered gold** across the brown Mullai wilderness, followed by flat papery pods.\n"
    },
    {
        "slug": "institution-palar-valley-traditional-leather-tanners-guilds-and-siddha-herbalists",
        "file": "institution-palar-valley-traditional-leather-tanners-guilds-and-siddha-herbalists.md",
        "category": "institution",
        "name_en": "Palar Valley Traditional Leather Tanners Guilds & Siddha Herbalists",
        "name_ta": "பாலாற்றுப் பள்ளத்தாக்கு பாரம்பரியத் தோல் பதனிடுவோர் கூட்டமைப்புகள் மற்றும் சித்த மருத்துவர்கள்",
        "era": "Medieval to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Social institutions of the Palar river basin leather economy: historical clusters of vegetable tanners across Ranipet, Walajapet, Ambur, Vaniyambadi and Pernambut; hereditary tanning families and community guilds (Jamaths and caste panchayats) that guarded organic avaram and myrobalan tanning recipes, shared pit-yards and regulated bark and hide trade; and Siddha Vaidya botanical cooperatives of forest herb gatherers and village healers who collected avaram flowers and medicinal plants from the Javadhu and Yelagiri hill forests.",
        "summary_ta": "பாலாற்றுப் படுகைத் தோல் பொருளாதாரத்தின் சமூக அமைப்புகள்: ராணிப்பேட்டை, வாலாஜாபேட்டை, ஆம்பூர், வாணியம்பாடி, பேர்ணாம்பட்டு முழுவதும் பரவிய தாவரப் பதனிடுவோர் கூட்டங்கள்; இயற்கை ஆவாரம் மற்றும் கடுக்காய் பதன முறைகளைக் காத்து, பொதுக் குழிமுற்றங்களைப் பகிர்ந்து, பட்டை மற்றும் தோல் வணிகத்தை ஒழுங்குபடுத்திய பரம்பரைக் குடும்பங்களும் ஜமாத், சமூகப் பஞ்சாயத்துக் கூட்டமைப்புகளும்; ஜவ்வாது, ஏலகிரி மலைக் காடுகளில் ஆவாரம்பூவும் மூலிகைகளும் சேகரிக்கும் சித்த வைத்தியக் கூட்டுறவுகள்.",
        "sources": [
            "North Arcot District Gazetteer",
            "Kennedy, J., Leather Industry Clusters of the Palar Basin (CLRI Survey)",
            "Tamil Nadu Siddha Herb Gatherers' Cooperative Records"
        ],
        "content": "# Palar Valley Traditional Leather Tanners Guilds & Siddha Herbalists\n\n### 1. The Tannery Belt of the Palar\n- Along the **Palar river** in the old North Arcot district a chain of tannery towns grew up: **Ranipet, Walajapet, Ambur, Vaniyambadi and Pernambut**. The river supplied soak water; the surrounding scrub supplied avaram bark.\n- By the late 1800s these towns tanned most of the **East India kips** shipped from Madras.\n\n### 2. Hereditary Guilds (*பதனிடுவோர் கூட்டமைப்பு*)\n- Tanning passed **father to son** in hereditary families. Community **Jamaths** and caste **panchayats** acted as guilds: they settled disputes, fixed wages, shared **pit-yards**, and jealously guarded each yard's **avaram-myrobalan liquor recipe**.\n- Merchant guilds advanced money for raw hides and bark and marketed the finished leather to Madras exporters.\n\n### 3. Siddha Vaidya Herb Cooperatives (*சித்த வைத்தியர்*)\n- In the same valley, hereditary **Siddha Vaidyars** and tribal herb gatherers of the **Javadhu and Yelagiri hills** gather avaram flowers, leaves and other forest herbs, supplying village healers and Siddha pharmacies through cooperatives.\n"
    },
    {
        "slug": "place-ranipet-ancient-palai-avaram-senna-and-tanning-haven",
        "file": "place-ranipet-ancient-palai-avaram-senna-and-tanning-haven.md",
        "category": "place",
        "name_en": "Ranipet: Ancient Palar Avaram Senna & Vegetable Tanning Haven",
        "name_ta": "ராணிப்பேட்டை - பண்டைய பாலாற்று ஆவாரம்பூ மற்றும் தோல் பதனிடும் தளம்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Ranipet (lat 12.9249, lng 79.3308), the 'Queen's Town' on the northern bank of the Palar River facing Arcot in Ranipet district, northern Tamil Nadu, founded by the Nawab of Arcot in honour of the widowed Rani of Gingee and celebrated for centuries as the epicentre of Indian vegetable leather tanning and the wild avaram bark commerce, surrounded by golden avaram scrub on the dry red plains.",
        "summary_ta": "ராணிப்பேட்டை (அட்சரேகை 12.9249, தீர்க்கரேகை 79.3308): வட தமிழ்நாட்டின் ராணிப்பேட்டை மாவட்டத்தில் ஆற்காட்டுக்கு எதிரே பாலாற்றின் வடகரையில், செஞ்சி ராணியின் நினைவாக ஆற்காடு நவாபால் நிறுவப்பட்ட 'ராணியின் நகரம்'; வறண்ட செம்மண் சமவெளியில் பொன்னிற ஆவாரம் புதர்களால் சூழப்பட்டு, பல நூற்றாண்டுகளாக இந்தியத் தாவரத் தோல் பதனிடுதல் மற்றும் காட்டு ஆவாரம்பட்டை வணிகத்தின் மையமாகப் புகழ்பெற்ற தளம்.",
        "sources": [
            "North Arcot District Manual (Cox, 1881)",
            "Imperial Gazetteer of India, Vol. XXI (1908)",
            "Ranipet District Administration Records"
        ],
        "content": "# Ranipet: Ancient Palar Avaram Senna & Vegetable Tanning Haven\n\n**Ranipet** (ராணிப்பேட்டை, `lat 12.9249, lng 79.3308`) stands on the **northern bank of the Palar River**, directly across from the old Nawabi capital of **Arcot**.\n\n### 1. The Queen's Town\n- Tradition holds that Nawab **Saadatullah Khan of Arcot** founded the town in the early 1700s in honour of the **widowed queen of Raja Desingh of Gingee**, who committed sati; hence *Rani-pettai*, the Queen's Town.\n\n### 2. Epicentre of Vegetable Tanning\n- The dry red plains around Ranipet are thick with **wild avaram scrub**, and the Palar sands give clean soak water. Here tanners founded long rows of **brick pit-yards**, and Ranipet became the hub of the **avaram bark trade**, with cartloads of bark arriving from the Javadhu foothills.\n- Its yards supplied **East India tanned hides and skins** to Madras and London, and the town remains a major leather centre of Tamil Nadu.\n\n### 3. Landscape\n- In the dry months the surrounding fallows and tank bunds glow **golden with avaram blossom**, the classic Mullai scrub of northern Tamil Nadu.\n"
    },
    {
        "slug": "text-siddha-materia-medica-gunapadam-and-sangam-mullai-descriptions-of-avaram",
        "file": "text-siddha-materia-medica-gunapadam-and-sangam-mullai-descriptions-of-avaram.md",
        "category": "text",
        "name_en": "Siddha Materia Medica Gunapadam & Sangam Mullai Descriptions of Avaram",
        "name_ta": "சித்த மருத்துவ குணபாடம் மற்றும் சங்க முல்லைப் பாடல்களில் ஆவாரம்பூ சிறப்புகள்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1600,
        "thinai": "texts",
        "summary_en": "Textual tradition of Avaram: the celebrated Siddha medical adage 'ஆவாரை பூத்திருக்க சாவாரைக் கண்டதுண்டோ' (Has anyone seen death where Avaram is in bloom?), with verses on its taste, potency and actions recorded in the Gunapadam Mooligai Vaguppu materia medica of herbs; alongside Sangam Akam poetry in Kuruntokai and Natrinai praising golden avarai blooms adorning the Mullai forest pastures in the rainy season of waiting.",
        "summary_ta": "ஆவாரம் பற்றிய நூல் மரபு: 'ஆவாரை பூத்திருக்க சாவாரைக் கண்டதுண்டோ' எனும் புகழ்பெற்ற சித்த மருத்துவப் பழமொழி, அதன் சுவை, வீரியம், செய்கைகள் பற்றிய பாடல்கள் குணபாடம் மூலிகை வகுப்பில் பதிவு; மேலும் குறுந்தொகை, நற்றிணை சங்க அகப்பாடல்களில் முல்லைக் காட்டு மேய்ச்சல் நிலங்களைக் கார்காலக் காத்திருப்பில் அணி செய்யும் பொன்னிற ஆவிரைப் பூக்களைப் போற்றும் வரிகள்.",
        "sources": [
            "Murugesa Mudaliar, K. S., Gunapadam Mooligai Vaguppu (1936)",
            "Kuruntokai (Mullai poems)",
            "Natrinai (Mullai poems)"
        ],
        "content": "# Siddha Materia Medica Gunapadam & Sangam Mullai Descriptions of Avaram\n\n### 1. The Siddha Adage\n- Every Tamil herbalist knows the saying **ஆவாரை பூத்திருக்க சாவாரைக் கண்டதுண்டோ** (*Avarai poothirukka saavaarai kandathundo?*): \"Has anyone seen people die where Avaram is in bloom?\" It proclaims avaram a guardian of life.\n\n### 2. Gunapadam Mooligai Vaguppu\n- The standard Siddha **materia medica of plants**, **Gunapadam Mooligai Vaguppu**, records avaram's **taste** (*suvai*: astringent, bitter), **potency** (*veeriyam*: cooling) and **post-digestive effect**, with verses on its use for Madhumegam, burning urine, body heat and skin disease, and for the five-part **Avarai Panchaangam** remedy.\n\n### 3. Sangam Mullai Poetry\n- In the Akam poems of **Kuruntokai** and **Natrinai**, the **avirai** (ஆவிரை) blossom glows gold along forest paths in the **Mullai** landscape, where the heroine awaits her lover's return with the rains. Its flowers were also woven into garlands for the bull-taming and cattle heroes of the pastoral tracts.\n"
    }
]

EDGES = [
    [
        "technology-avaram-bark-extraction-vegetable-tanning-and-collagen-crosslinking",
        "produces",
        "artifact-tanned-morocco-calf-hides-leather-aprons-and-tanning-vats",
        "material_culture",
        "Medieval to Modern Era",
        "Counter-current avaram bark liquor converts limed pelts into pale export-grade Madras calf and Morocco leather",
        "Craft Observation"
    ],
    [
        "technology-avaram-bark-extraction-vegetable-tanning-and-collagen-crosslinking",
        "applies_concept",
        "concept-polyphenolic-condensed-tannin-chemistry-and-microbial-rot-inhibition",
        "material_culture",
        "Medieval to Modern Era",
        "Bark proanthocyanidins crosslink hide collagen and denature bacterial proteases",
        "Biochemical Analysis"
    ],
    [
        "technology-avaram-poo-golden-blossom-drying-decoction-and-skin-formulation",
        "produces",
        "artifact-avaram-herbal-powder-kashayam-infusion-pots-and-cooling-pastes",
        "material_culture",
        "Classical to Modern Era",
        "Shade-dried avaram petals become kashayam, petal powder and cooling sandalwood pastes",
        "Craft Observation"
    ],
    [
        "technology-avaram-poo-golden-blossom-drying-decoction-and-skin-formulation",
        "applies_concept",
        "concept-siddha-madhumegam-sugar-metabolism-regulation-and-cooling-kayakalpam",
        "material_culture",
        "Classical to Modern Era",
        "Avarampoo kashayam is the household remedy for Madhumegam and Pitham heat",
        "Pharmacological Study"
    ],
    [
        "concept-mullai-scrub-jungle-botany-and-golden-avaram-phenology-in-arid-tracts",
        "supplies",
        "technology-avaram-bark-extraction-vegetable-tanning-and-collagen-crosslinking",
        "material_culture",
        "Medieval to Modern Era",
        "Wild avaram shrubs of the dry scrub supply the tannin-rich bark harvested for tanning",
        "Botanical Survey"
    ],
    [
        "concept-mullai-scrub-jungle-botany-and-golden-avaram-phenology-in-arid-tracts",
        "supplies",
        "technology-avaram-poo-golden-blossom-drying-decoction-and-skin-formulation",
        "material_culture",
        "Classical to Modern Era",
        "Year-round golden blooming provides a continuous flower harvest for decoctions and skin powders",
        "Botanical Survey"
    ],
    [
        "institution-palar-valley-traditional-leather-tanners-guilds-and-siddha-herbalists",
        "practices",
        "technology-avaram-bark-extraction-vegetable-tanning-and-collagen-crosslinking",
        "material_culture",
        "Medieval to Modern Era",
        "Hereditary Palar tanning guilds guard avaram-myrobalan pit liquor recipes",
        "Historical Record"
    ],
    [
        "institution-palar-valley-traditional-leather-tanners-guilds-and-siddha-herbalists",
        "located_in",
        "place-ranipet-ancient-palai-avaram-senna-and-tanning-haven",
        "material_culture",
        "Medieval to Modern Era",
        "Ranipet is the leading tannery town of the Palar valley guild cluster",
        "Geographical Survey"
    ],
    [
        "place-ranipet-ancient-palai-avaram-senna-and-tanning-haven",
        "hosts",
        "artifact-tanned-morocco-calf-hides-leather-aprons-and-tanning-vats",
        "material_culture",
        "Medieval to Modern Era",
        "Ranipet's brick pit-yards produced East India tanned calf and goat skins for export",
        "Geographical Survey"
    ],
    [
        "text-siddha-materia-medica-gunapadam-and-sangam-mullai-descriptions-of-avaram",
        "documents",
        "concept-siddha-madhumegam-sugar-metabolism-regulation-and-cooling-kayakalpam",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Gunapadam Mooligai Vaguppu records avaram's cooling potency and use against Madhumegam",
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
