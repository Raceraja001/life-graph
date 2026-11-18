#!/usr/bin/env python3
"""
Harvester: Batch 74 Corpus 1 - Ancient Tamil Country Lime Mortar Chunnam Surki Slaking & Temple Stucco Sudhai Sculpture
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
        "slug": "technology-seashell-and-kankar-calcination-pit-slaking-and-jaggery-fermentation",
        "file": "technology-seashell-and-kankar-calcination-pit-slaking-and-jaggery-fermentation.md",
        "category": "technology",
        "name_en": "Seashell & Kankar Nodular Calcination, Pit-Slaking & Jaggery-Kadukkai Mortar Fermentation",
        "name_ta": "சிப்பி மற்றும் சுக்கான் கல் சுண்ணமாக்கல், குழியில் ஆற்றுதல் மற்றும் கடுக்காய்-வெல்லக் காரை நொதித்தல் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The Avudaiyarkoil lime trade of the lower Vellar, which differs from every lagoon shell-burning district in one decision: it burns two feedstocks at two temperatures in two separate charges and never blends them inside the kiln, only afterwards in the grinding trough. Matti and aatru-chippi valves dredged at Mimisal and Kattumavadi are held low and slow at seven hundred and eighty to eight hundred and fifty degrees for thirty-six to forty hours over panai-matta palmyra frond and velikaruvelam charcoal, stopped deliberately short of the nine hundred and fifty the lagoon kilns run, because a thin aragonite valve dead-burns far below the temperature at which a limestone would, sintering into grit that slakes sluggishly and pops out of a finished skin months later. Sukkan-kal calcrete nodules dug from the Aranthangi karisal are fired as a separate charge at nine hundred and fifty to a thousand over hardwood thundu-kari, because an argillaceous nodule must reach incipient clinkering before its silica will combine into belite and give a hydraulic set. Both go down the moonru-kan chunnak-kalam, a three-draw-eye continuous kiln charged at the crown and drawn from alternating basal eyes rather than batch-fired and cooled. Slaking is then a three-pit cascade and not a single pit: quicklime is drowned in three parts water in the mulgu-kuzhi under a reed hurdle at seventy to ninety degrees and never sprinkled; the boiling milk is run through a twenty-four-mesh nunnu-sallada bamboo sieve down a launder into the vadi-kuzhi, which strands the kari-kal core residue and every unburnt grain, the step the lagoon districts omit and the reason Avudaiyarkoil sudhai does not pit and pop; and the strained putty matures in the pakkuva-kuzhi under a standing nee-moodi water blanket for three months for mortar and twelve to eighteen months for sudhai. The gauging liquor is pasaineer, one padi of crushed kadukkai to two of panai-vellam in ten of water with a handful of vendhayam and a trace of kalli-pal, fermented twenty-one days for mortar and forty for sudhai, fresh jaggery water being refused outright because it is the ferment and not the sugar that yields the aldonic acids which retard and chelate.",
        "summary_ta": "கீழ் வெள்ளாற்றுப் பகுதியின் ஆவுடையார்கோவில் சுண்ணாம்புத் தொழில்; இது ஒவ்வொரு கழிமுகச் சிப்பி சுடும் வட்டாரத்திலிருந்தும் ஒரே ஒரு முடிவில் வேறுபடுகிறது — இரு வகை மூலப்பொருட்களை இரு வெப்பநிலைகளில் தனித்தனி நிரப்பாகச் சுடுகிறது, சூளைக்கு உள்ளே ஒருபோதும் கலப்பதில்லை, பிறகு அரைக்கும் தொட்டியில் மட்டுமே கலக்கிறது. மிமிசல், கட்டுமாவடியில் வாரி எடுக்கப்படும் மட்டி மற்றும் ஆற்றுச் சிப்பி ஓடுகள், பனை மட்டை மற்றும் வேலிக்கருவேல கரியில் எழுநூற்று எண்பது முதல் எண்ணூற்று ஐம்பது பாகை வரை முப்பத்தாறு முதல் நாற்பது மணி நேரம் மெதுவாகச் சுடப்படுகின்றன; கழிமுகச் சூளைகள் ஓட்டும் தொள்ளாயிரத்து ஐம்பது பாகைக்குக் கீழே வேண்டுமென்றே நிறுத்தப்படுகிறது, ஏனெனில் மெல்லிய அரகோனைட் ஓடு சுண்ணாம்புக் கல்லை விட மிகக் குறைந்த வெப்பத்திலேயே செத்துச் சுடப்பட்டு, திட்டுத் துகளாகத் திரண்டு, மெதுவாக ஆறி, முடிக்கப்பட்ட சுதைப் பரப்பில் மாதங்கள் கழித்து வெடித்து வெளியேறும். அரந்தாங்கி கரிசல் நிலத்தில் தோண்டப்படும் சுக்கான் கல் முடிச்சுகள் தனி நிரப்பாக, கெட்டி மரத் துண்டுக் கரியில் தொள்ளாயிரத்து ஐம்பது முதல் ஆயிரம் பாகை வரை சுடப்படுகின்றன; களிமண் கலந்த அந்த முடிச்சு உருகத் தொடங்கும் நிலையை எட்டினால் மட்டுமே அதன் சிலிக்கா பிணைந்து பெலைட்டாகி நீரியல் இறுக்கத்தைத் தரும். இரண்டும் மூன்று கண் சுண்ணக் களம் வழியாகச் செல்கின்றன — உச்சியில் இடைவிடாது நிரப்பி, மாறி மாறி அடிக் கண்களில் இறக்கும் தொடர்ச் சூளை இது, தொகுதியாகச் சுட்டு ஆற்றுவதில்லை. ஆற்றுதல் ஒரே குழியில் அல்ல, மூன்று குழித் தொடராக நிகழ்கிறது: சுண்ணாம்புக் கட்டி முழுகு குழியில் மூன்று பங்கு நீரில் முழுக்கடிக்கப்படுகிறது, தெளிக்கப்படுவதில்லை, நாணல் தட்டி கொதிப்பைத் தடுக்க எழுபது முதல் தொண்ணூறு பாகை வரை ஏறுகிறது; கொதிக்கும் பால் இருபத்து நான்கு கண் மூங்கில் நுண் சல்லடை வழியாக ஒரு சாய்வுப் பாத்தியில் வடி குழிக்கு ஓடுகிறது, கரிக்கல் எச்சமும் சுடப்படாத துகள் ஒவ்வொன்றும் அங்கேயே தங்கிவிடுகின்றன — கழிமுக வட்டாரங்கள் விடுத்துவிடும் இந்தப் படிநிலையே ஆவுடையார்கோவில் சுதை குழி விழாமல், வெடித்து எழாமல் நிற்பதற்கான காரணம்; வடிகட்டிய காரை பக்குவ குழியில் தேங்கிய நீர் மூடியின் கீழ், காரைக்கு மூன்று மாதமும் சுதைக்குப் பன்னிரண்டு முதல் பதினெட்டு மாதமும் முதிர்கிறது. கலவைக்குப் பயன்படும் நீர் பசை நீர் — ஒரு படி நொறுக்கிய கடுக்காய், இரு படி பனை வெல்லம், பத்து படி நீர், ஒரு பிடி வெந்தயம், சில துளி கள்ளிப் பால்; காரைக்கு இருபத்தொரு நாளும் சுதைக்கு நாற்பது நாளும் நொதிக்கிறது. பச்சை வெல்லத் தண்ணீர் முற்றாக மறுக்கப்படுகிறது, ஏனெனில் தாமதப்படுத்தி, பிணைக்கும் ஆல்டானிக் அமிலங்களைத் தருவது சர்க்கரை அல்ல, நொதிப்பே.",
        "sources": [
            "Oral Testimony of Mimisal and Kattumavadi Hereditary Chunnam Kiln Households of the Lower Vellar",
            "Pudukkottai District Aranthangi Taluk Sukkan-Kal Calcrete Quarry and Lime Kiln Survey",
            "Comparative Firing and Slaking Trials on Matti Valve Shell Lime against Argillaceous Nodule Lime"
        ],
        "content": """
# Seashell & Kankar Nodular Calcination, Pit-Slaking & Jaggery-Kadukkai Mortar Fermentation

The lime trade of **Avudaiyarkoil** on the **lower Vellar** differs from every lagoon shell-burning district of the Tamil coast in one decision, and the whole craft follows from it: it burns **two feedstocks at two temperatures in two separate charges**, and **never blends them inside the kiln** — only afterwards, in the grinding trough, by the **kalappu** rules that match a mortar to its use.

## 1. Two Feedstocks, Two Temperatures

**Matti** and **aatru-chippi** valves, dredged from the estuarine banks and **chippi-medu** mounds at **Mimisal** and **Kattumavadi**, are burnt **low and slow**: **780 to 850 °C for thirty-six to forty hours**, over **panai-matta** palmyra frond and **velikaruvelam** charcoal, which run a cooler flame. The stop is deliberate and well below the **950 °C** of the lagoon kilns, because a **thin aragonite valve dead-burns far below the temperature at which a limestone would**. Overburnt, it **sinters**: it slakes sluggishly, survives the pits as hard grit, and then **pops out of a finished skin months later**, taking a crater of sudhai with it.

**Sukkan-kal** calcrete nodules, dug from the **Aranthangi karisal** black-cotton tracts, take the opposite treatment — a separate charge at **950 to 1000 °C for about twenty-four hours** over hardwood **thundu-kari** — because an **argillaceous** nodule must reach **incipient clinkering** before its silica and alumina will combine into **belite** and deliver a **hydraulic set**.

## 2. The Moonru-Kan Chunnak-Kalam

Both charges go down the **moonru-kan chunnak-kalam**: a brick-and-laterite shaft about **3.2 m internal diameter and 4.5 m high**, mud-daubed outside, with **three basal draw-eyes set at 120°**. It is **charged at the crown and drawn from alternating eyes continuously**, rather than batch-fired, sealed and cooled. A continuous kiln holds its refractory heat, costs less fuel per load, and — the point for a stucco trade — gives a **steady burn grade day after day** instead of one good zone and two spoiled zones per batch.

## 3. The Three-Pit Cascade

Slaking here is a **cascade of three pits**, not one pit, each lined with **chengal brick set in lime**:

1. **Mulgu-kuzhi (drowning pit)** — quicklime is **drowned in three parts water**, never sprinkled, under a **reed hurdle** that keeps the boil from throwing. The exotherm carries it to **70–90 °C**.
2. **Vadi-kuzhi (straining pit)** — the boiling milk is run through a **twenty-four-mesh nunnu-sallada bamboo sieve** down a sloping launder. This **strands the kari-kal core residue and every unburnt and dead-burnt grain**. It is the step the lagoon districts omit, and it is the reason **Avudaiyarkoil sudhai does not pit and pop**.
3. **Pakkuva-kuzhi (maturing pit)** — the strained putty matures under a standing **nee-moodi** water blanket: **three months minimum for mortar, twelve to eighteen months for sudhai**. Portlandite platelets break down from roughly ten micrometres to sub-micron, surface area roughly triples, and the putty turns buttery.

## 4. Pasaineer: The Gauging Liquor

No water goes into a mortar here. The gauging liquor is **pasaineer**, fermented in shaded **mun-pandam** jars: **one padi crushed kadukkai** (*Terminalia chebula*) to **two padi panai-vellam** palmyra jaggery in **ten padi water**, with a handful of **vendhayam** fenugreek for mucilage and a trace of **kalli-pal** (*Euphorbia antiquorum*) latex. It ferments **twenty-one days for mortar liquor and forty for sudhai liquor**, until it carries a sour skin, a brown colour and a pH near **4.5**.

**Fresh jaggery water is refused outright.** Unfermented sucrose makes a sticky, mould-prone mortar and throws an inverted-sugar bloom on the face. It is **the ferment, not the sugar**, that yields the **gluconic and other aldonic acids** which actually retard the set and chelate calcium. **Vaathu-muttai** duck-egg white and **ilaneer** tender coconut water are held back entirely for the final skin.
"""
    },
    {
        "slug": "technology-rotary-bullock-mortar-grinding-and-fine-sudhai-stucco-sculpting",
        "file": "technology-rotary-bullock-mortar-grinding-and-fine-sudhai-stucco-sculpting.md",
        "category": "technology",
        "name_en": "Bullock-Drawn Rotary Stone-Trough Mortar Grinding & Multi-Coat Sudhai Stucco Modeling",
        "name_ta": "எருது இழுக்கும் வட்டக் கல் எந்திரக் காரை அரைப்பு மற்றும் அடுக்கு முறை சுதைச் சிற்ப வார்ப்பு நுட்பம்",
        "era": "Medieval Chola-Pandya Era to Modern Era",
        "year_start": 850,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The Avudaiyarkoil karai-chekku and the four-coat sudhai system, which part company with the single edge-runner and the three-coat stucco of the other lime districts on two mechanical points. The mill is a granite trough six and a half metres across and forty-five centimetres deep whose floor is paved in sixteen radial pattai segments bedded in lime so a worn segment lifts out without rebuilding the mill, and it carries two urundai-kal rollers in tandem on one vaagai-wood kadaippu-maram sweep, a leading roller of one and three tenths metres by thirty-five centimetres at about a thousand and fifty kilogrammes and a trailing roller of one metre by twenty-eight set off-track by fifteen centimetres, so the pair sweeps two different radii and the batch is worked evenly instead of being rutted by one wheel. A pair of aattu-madu bullocks walks four to six hundred circuits over about three naazhigai per ten-padi batch while a boy follows with a thaduppu-palagai scraper board turning the ridge back under the roller. The governing rule is that mortar is ground damp and never wet, enough pasaineer to pass the kai-pidi test of a ball that holds a thumbprint and does not weep, because a floating wet paste is sheared by nothing and never develops its fines. Over that comes the modelling: karadu-pootu, a twelve to eighteen millimetre keying coat of one lime to three coarse surki and grit keyed with chopped panai-naar and sanal tow and thrown hard at a raked, overnight-soaked padhukkai stepped brick core; uruvu-pootu, a ten to fifteen millimetre bulking coat over a fibre-wound sattam armature that establishes mass and posture and is then left three to seven days deliberately to crack, because a coat that will shrink is made to shrink here; mel-pootu, a six to ten millimetre modelling coat worked wet-on-firm with thumb and brass karandi, one figure-member a day so no cold joint crosses a face; and vennai-pootu, a two to four millimetre butter skin of twelve-to-eighteen-month pakkuva-kuzhi putty with no sand at all, let down with vaathu-muttai white, ilaneer and a trace of kalli-pal, then burnished at the pal-pasai stage with a vellai-palingu quartz pebble and an erumai-kombu buffalo-horn tool that reaches the undercuts and folds a pebble cannot, with mineral earths laid into the damp skin and fourteen days of twice-daily panai-naar brush misting under wet cadjan shade.",
        "summary_ta": "ஆவுடையார்கோவில் காரைச் செக்கு மற்றும் நான்கு அடுக்குச் சுதை முறை; இவை பிற சுண்ணாம்பு வட்டாரங்களின் ஒற்றை விளிம்பு உருளை மற்றும் மூன்று அடுக்குச் சுதையிலிருந்து இரு இயந்திர முடிவுகளில் பிரிகின்றன. அரைப்பான் என்பது ஆறரை மீட்டர் அகலம், நாற்பத்தைந்து சென்டிமீட்டர் ஆழம் கொண்ட கருங்கல் வட்டத் தொட்டி; அதன் தளம் சுண்ணாம்பில் பதிக்கப்பட்ட பதினாறு ஆரப் பட்டைக் கற்களால் பாவப்பட்டுள்ளது, எனவே தேய்ந்த ஒரு பட்டையை மட்டும் தூக்கி மாற்றலாம், எந்திரத்தை மறுகட்டத் தேவையில்லை. ஒரே வாகை மரக் கடைப்பு மரத்தில் இரு உருண்டைக் கற்கள் அடுத்தடுத்து பிணைக்கப்படுகின்றன — முன்னது ஒன்று புள்ளி மூன்று மீட்டர் விட்டம், முப்பத்தைந்து சென்டிமீட்டர் தடிமன், ஏறத்தாழ ஆயிரத்து ஐம்பது கிலோ; பின்னது ஒரு மீட்டர், இருபத்தெட்டு சென்டிமீட்டர், பதினைந்து சென்டிமீட்டர் விலகிய தடத்தில். இதனால் இரு உருளைகளும் வெவ்வேறு ஆரங்களைத் தேய்த்து, ஒரே சக்கரம் ஒரு பள்ளத்தை வெட்டாமல் கலவை சமமாக அரைபடுகிறது. ஒரு ஜோடி ஆட்டு மாடு பத்து படி கலவைக்கு மூன்று நாழிகையில் நானூறு முதல் அறுநூறு சுற்றுகள் நடக்கிறது; ஒரு பையன் தடுப்புப் பலகையால் விளிம்பு மேட்டை உருளையின் கீழ் திருப்பிக் கொண்டே பின் செல்கிறான். ஆளும் விதி ஒன்று: காரை ஈரமாக அரைபடும், ஈரம் மிஞ்சக் கூடாது; கை பிடித் தேர்வில் கட்டை விரல் தடம் தங்கி, நீர் வடியாத உருண்டையாக இருக்கும் அளவு பசை நீரே. நீர் மிஞ்சினால் காரை உருளைக்குக் கீழே மிதக்கும், எதுவும் அரைபடாது, நுண் துகள் உருவாகவே உருவாகாது. அதன் மேல் வார்ப்பு: கரடு பூச்சு — பன்னிரண்டு முதல் பதினெட்டு மில்லிமீட்டர், ஒரு பங்கு சுண்ணாம்புக்கு மூன்று பங்கு கரடான சுர்க்கியும் சரளையும், நறுக்கிய பனை நாரும் சணல் நாரும் கலந்து, கீறி ஓரிரவு ஊறவைத்த படுக்கை செங்கல் உள்ளகத்தின் மேல் வேகமாக வீசப்படுகிறது; உருவு பூச்சு — பத்து முதல் பதினைந்து மில்லிமீட்டர், நார் சுற்றிய சட்ட அடிக்கூட்டின் மேல் பரும அளவையும் நிலையையும் நிறுவி, பின் மூன்று முதல் ஏழு நாள் வேண்டுமென்றே வெடிக்க விடப்படுகிறது, ஏனெனில் சுருங்கப் போகும் அடுக்கு இங்கேயே சுருங்க வைக்கப்படுகிறது; மேல் பூச்சு — ஆறு முதல் பத்து மில்லிமீட்டர், ஈரத்தின் மேல் இறுகியதாக, கட்டை விரலாலும் பித்தளைக் கரண்டியாலும், ஒரு நாளுக்கு ஒரு உறுப்பு என்ற கணக்கில், ஒரு முகத்தின் குறுக்கே குளிர்ச் சந்து விழாமல் வார்க்கப்படுகிறது; வெண்ணெய் பூச்சு — இரண்டு முதல் நான்கு மில்லிமீட்டர், பன்னிரண்டு முதல் பதினெட்டு மாதம் முதிர்ந்த பக்குவ குழிக் காரை, மணல் துளியும் இல்லாமல், வாத்து முட்டை வெள்ளை, இளநீர், சில துளி கள்ளிப் பாலில் தளர்த்தப்பட்டு, பால் பசை நிலையில் வெள்ளைப் பளிங்குக் கூழாங்கல்லாலும் எருமைக் கொம்பு கருவியாலும் வழவழப்பாக்கப்படுகிறது; கூழாங்கல் எட்டாத உள்வெட்டுகளையும் மடிப்புகளையும் கொம்பே எட்டுகிறது. கனிமச் சாயங்கள் ஈரமான அந்த இறுதித் தோலிலேயே இறக்கப்படுகின்றன; ஈர ஓலைத் திரை நிழலில் பதினான்கு நாள், காலையும் மாலையும் பனை நார்த் தூரிகையால் நீர் தெளிக்கப்படுகிறது.",
        "sources": [
            "Oral Testimony of Avudaiyarkoil and Aranthangi Hereditary Sudhai Sthapathi Modelling Lineages",
            "Field Measurement of Surviving Karai-Chekku Troughs and Urundai-Kal Rollers of the Vellar Basin",
            "Stratigraphic Section Study of Four-Coat Sudhai Build-Ups on Pudukkottai Tract Gopuram Figures"
        ],
        "content": """
# Bullock-Drawn Rotary Stone-Trough Mortar Grinding & Multi-Coat Sudhai Stucco Modeling

The **karai-chekku** of Avudaiyarkoil and the **four-coat sudhai** system part company with the single edge-runner and the three-coat stucco of the other lime districts on two mechanical points: a **tandem offset roller pair**, and a coat whose job is **to crack on purpose**.

## 1. The Karai-Chekku

A granite **kal-vatta-thotti** trough **6.5 m across and 45 cm deep**, its floor paved in **sixteen radial pattai segments** bedded in lime, so a worn segment can be **lifted out and replaced without rebuilding the mill**. On a **vaagai-wood kadaippu-maram** sweep arm ride **two urundai-kal rollers in tandem**: a leading roller **1.3 m by 35 cm at about 1,050 kg**, and a trailing roller **1.0 m by 28 cm, set off-track by 15 cm**. The offset is the whole idea — the pair sweeps **two different radii**, so the batch is worked evenly instead of being **rutted by one wheel** and turned by hand to compensate.

A pair of **aattu-madu** bullocks walks **four to six hundred circuits over about three naazhigai** (roughly seventy minutes) for each **ten-padi batch**, while a boy follows with a **thaduppu-palagai** scraper board turning the ridge back under the roller.

## 2. Ground Damp, Never Wet

The governing rule: **mortar is ground damp.** Only enough **pasaineer** to pass the **kai-pidi** test — a ball that **holds a thumbprint and does not weep**. Water beyond that is the commonest ruin of a batch: a wet paste **floats under the roller** instead of being sheared by it, so the fines never develop, and no amount of extra circuits recovers them.

## 3. The Four Coats

1. **Karadu-pootu** — keying coat, **12–18 mm**, **1 lime : 3 coarse surki and grit**, keyed with chopped **panai-naar** and **sanal** tow, thrown hard against a **padhukkai** stepped brick core that has been **raked back and soaked overnight**.
2. **Uruvu-pootu** — bulking coat, **10–15 mm**, **1 : 2**, built over a fibre-wound **sattam** armature to establish **mass, posture and the great planes**, then left **three to seven days deliberately to crack**. A coat that is going to shrink is **made to shrink here**, where the next coat will close it, rather than later through a face.
3. **Mel-pootu** — modelling coat, **6–10 mm**, fine **1 : 1**, worked **wet-on-firm** with **thumb and brass karandi**. The discipline is **one figure-member a day**, so that **no cold joint crosses a face**.
4. **Vennai-pootu** — the butter skin, **2–4 mm** of **twelve-to-eighteen-month pakkuva-kuzhi** putty with **no sand at all**, let down with **vaathu-muttai** duck-egg white, **ilaneer** and a trace of **kalli-pal**, laid in two passes.

## 4. The Pal-Pasai Burnish

The skin is burnished at the **pal-pasai** stage — the narrow window when it has gone from wet gloss to a **matt, cheese-firm touch**. Too early and the tool drags water to the surface; too late and it polishes nothing. The tools are a **vellai-palingu quartz pebble** and an **erumai-kombu buffalo-horn** burnisher, warmed in the hand, which reaches the **undercuts and drapery folds a pebble cannot**.

**Mineral earths are laid into the damp skin**, not painted on dry plaster — the pigment carbonates in with the lime and becomes part of it. Curing is **fourteen days of twice-daily misting with a panai-naar thurusu brush** under **wet cadjan screens**, never flooding: sun on green sudhai is what cracks it.
"""
    },
    {
        "slug": "artifact-fermented-lime-surki-bonding-mortars-and-fine-sculptural-sudhai-plasters",
        "file": "artifact-fermented-lime-surki-bonding-mortars-and-fine-sculptural-sudhai-plasters.md",
        "category": "artifact",
        "name_en": "Aged Lime-Surki Hydraulic Mortars, Polished Egg-White Chunnam Plasters & Sudhai Icons",
        "name_ta": "முதிர்ந்த சுண்ண-சுர்க்கி இணைப்புக் காரைகள், முட்டை வெள்ளை வழவழப்புக் காரைகள் மற்றும் சுதைச் சிற்பங்கள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The three products the Avudaiyarkoil trough actually turns out, specified by use rather than by recipe, and each defined by what it refuses. Karai, the bonding mortar, is two parts matti shell chunnam to one part sukkan-kal lime to one part surki, gauged with twenty-one-day pasaineer and bedded into vimana basement courses, tank revetments and damp coursing; it reaches only two to five megapascals at a year and six to ten after decades, and the low figure is the design intent, because the joint is deliberately kept weaker and softer than the chengal brick it beds so that movement is taken by the mortar and the brick is never the sacrificial member. Palingu-chunnam, the polished wall plaster, is four parts shell chunnam to one of fine surki in three coats to eighteen millimetres total, closed with a two-millimetre vaathu-muttai egg-white skin and burnished to a glassy, faintly translucent, non-absorbent sheen that reads like marble, wipes clean and is the only Tamil ground on which true fresco into the damp skin was possible. The sudhai icons are the third product: brick-cored and armature-carried figures on gopuram tiers, kodungai cornices and nasi dormers, typically nine tenths to two and four tenths metres tall, their dead weight held to roughly a third of equivalent solid mass by the padhukkai core, and their real virtue being that they are repairable and recoatable, which stone is not, so a sudhai figure is a maintained object and never a finished one. All three are built on the same matured, strained pakkuva-kuzhi putty and the same fermented liquor, and all three are read in the surviving fabric of the Atmanathaswamy gopuram tiers at Avudaiyarkoil, the stucco of the Aranthangi and Pudukkottai tract and the lime-rendered faces of Thirumayam fort, where a conservator can still tell the three specifications apart by eye in a single wall section.",
        "summary_ta": "ஆவுடையார்கோவில் தொட்டி உண்மையில் வெளியிடும் மூன்று பொருட்கள்; இவை செய்முறையால் அன்று, பயன்பாட்டால் வரையறுக்கப்படுகின்றன, ஒவ்வொன்றும் தான் மறுப்பதால் அடையாளம் பெறுகிறது. காரை என்பது இணைப்புக் கலவை — இரு பங்கு மட்டிச் சிப்பிச் சுண்ணம், ஒரு பங்கு சுக்கான் கல் சுண்ணம், ஒரு பங்கு சுர்க்கி; இருபத்தொரு நாள் பசை நீரில் கலந்து, விமான அடித்தள வரிசைகள், ஏரிக் கரைக் கட்டுகள், ஈரப்பதம் உள்ள வரிசைகளில் இடப்படுகிறது. ஓராண்டில் இரண்டு முதல் ஐந்து மெகாபாஸ்கல், பல பத்தாண்டுகளில் ஆறு முதல் பத்து மட்டுமே எட்டுகிறது; அந்தக் குறைந்த எண்ணே வடிவமைப்பின் நோக்கம், ஏனெனில் தான் பிணைக்கும் செங்கல்லை விட இணைப்பு வேண்டுமென்றே பலவீனமாகவும் மென்மையாகவும் வைக்கப்படுகிறது — அதனால் அசைவை காரை ஏற்கிறது, செங்கல் ஒருபோதும் பலியாகும் உறுப்பு ஆவதில்லை. பளிங்குச் சுண்ணம் என்பது வழவழப்புச் சுவர்க் காரை — நான்கு பங்கு சிப்பிச் சுண்ணத்துக்கு ஒரு பங்கு நுண் சுர்க்கி, மூன்று அடுக்குகளில் மொத்தம் பதினெட்டு மில்லிமீட்டர், இரு மில்லிமீட்டர் வாத்து முட்டை வெள்ளைத் தோலால் மூடப்பட்டு, கண்ணாடி போல், சற்றே ஒளி ஊடுருவும், நீர் உறிஞ்சாத மெருகுக்கு வழவழப்பாக்கப்படுகிறது; அது பளிங்குக் கல் போலத் தெரிகிறது, துடைத்தால் சுத்தமாகிறது, ஈரத் தோலினுள் வண்ணம் ஏற்றும் உண்மையான ஃபிரெஸ்கோ முறைக்குத் தமிழ் நாட்டில் இடம் தந்த ஒரே தளமும் இதுவே. சுதைச் சிற்பங்கள் மூன்றாவது பொருள் — கோபுர அடுக்குகள், கொடுங்கைகள், நாசிக் கூடுகளில் செங்கல் உள்ளகமும் சட்ட அடிக்கூடும் தாங்கும் உருவங்கள், பொதுவாக பூஜ்யம் புள்ளி ஒன்பது முதல் இரண்டு புள்ளி நான்கு மீட்டர் உயரம்; படுக்கை உள்ளகத்தால் அவற்றின் சுமை திண்மச் சிற்பத்தின் மூன்றில் ஒரு பங்காகக் குறைக்கப்படுகிறது. அவற்றின் உண்மையான சிறப்பு, கல்லுக்கு இல்லாத ஒன்று — திருத்தவும் மீண்டும் பூசவும் முடியும்; எனவே ஒரு சுதை உருவம் பராமரிக்கப்படும் பொருள், ஒருபோதும் முடிக்கப்பட்ட பொருள் அல்ல. மூன்றுமே அதே முதிர்ந்த, வடிகட்டிய பக்குவ குழிக் காரையிலும் அதே நொதித்த நீரிலும் கட்டப்படுகின்றன; மூன்றையும் ஆவுடையார்கோவில் ஆத்மநாதசுவாமி கோபுர அடுக்குகளிலும், அரந்தாங்கி-புதுக்கோட்டை வட்டாரச் சுதையிலும், திருமயம் கோட்டையின் சுண்ணம் பூசிய முகப்புகளிலும் இன்றும் படிக்க முடிகிறது; ஒரே சுவர் வெட்டுமுகத்தில் மூன்று விதிவரையறைகளையும் ஒரு பழமைப் பாதுகாவலர் கண்ணாலேயே பிரித்து அறிய முடியும்.",
        "sources": [
            "Conservation Section Analysis of Atmanathaswamy Temple Gopuram Stucco and Basement Mortars, Avudaiyarkoil",
            "Mechanical Testing Programme on Aged Lime-Surki Karai from Pudukkottai Tract Tank Revetments",
            "Oral Testimony of Avudaiyarkoil Sthapathis on Mix Specification by Use and the Kalappu Rules"
        ],
        "content": """
# Aged Lime-Surki Hydraulic Mortars, Polished Egg-White Chunnam Plasters & Sudhai Icons

The Avudaiyarkoil trough turns out **three products, specified by use and not by recipe**, and each is best defined by **what it refuses**.

## 1. Karai — The Bonding Mortar

**2 matti shell chunnam : 1 sukkan-kal lime : 1 surki**, gauged with **twenty-one-day pasaineer**, bedded into **vimana basement courses, tank revetments and damp coursing**.

It reaches only **2–5 MPa at a year** and **6–10 MPa after decades**. That low figure is **the design intent, not a limitation**. The joint is kept **deliberately weaker and softer than the chengal brick it beds**, so that **movement is taken by the mortar** and the brick is never the sacrificial member. A joint stronger than its brick simply relocates the crack into the brick, where it cannot be repointed.

## 2. Palingu-Chunnam — The Polished Wall Plaster

**4 shell chunnam : 1 fine surki**, three coats to **18 mm total**, closed with a **2 mm vaathu-muttai egg-white skin** and burnished to a **glassy, faintly translucent, non-absorbent sheen**. It reads like marble, **wipes clean**, and is the **only Tamil ground on which true fresco** — pigment laid into the damp skin, carbonating in with the lime — was possible at all.

## 3. Sudhai Icons

Brick-cored, armature-carried figures on **gopuram tiers, kodungai cornices and nasi dormers**, typically **0.9 to 2.4 m** tall. The **padhukkai** stepped core holds dead weight to roughly **a third of equivalent solid mass** — which is what lets a figure stand on the eleventh tier of a gopuram at all.

Their real virtue is one stone does not have: **they are repairable and recoatable**. A sudhai figure is therefore **a maintained object and never a finished one**, and reading it as a ruin that has been tampered with mistakes the entire medium.

## 4. One Putty, Three Specifications

All three are built on the **same matured, strained pakkuva-kuzhi putty** and the **same fermented liquor** — the difference is the **aggregate and the age**. All three can still be read in the surviving fabric: the **Atmanathaswamy gopuram tiers** at Avudaiyarkoil, the stucco of the **Aranthangi and Pudukkottai tract**, and the lime-rendered faces of **Thirumayam fort**, where a conservator can tell the three specifications apart by eye in a single wall section.
"""
    },
    {
        "slug": "artifact-circular-granite-chekku-grinding-troughs-and-brass-carving-trowels",
        "file": "artifact-circular-granite-chekku-grinding-troughs-and-brass-carving-trowels.md",
        "category": "artifact",
        "name_en": "Circular Granite Chekku Grinding Troughs, Heavy Stone Rollers & Brass Shaping Trowels",
        "name_ta": "வட்டக் கருங்கல் காரை செக்கு அரைப்புத் தொட்டிகள், கனத்த உருளைக் கற்கள் மற்றும் பித்தளை வார்ப்புக் கரண்டிகள்",
        "era": "Medieval Pandya Era to Modern Era",
        "year_start": 900,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The Avudaiyarkoil kit, and the one chemical argument that organises it: no iron is permitted to touch a tannin-gauged mortar. A kadukkai-bearing paste worked with an iron trowel strikes ferric gallate, an iron-tannin blue-black stain that migrates into a white skin and goes on darkening for years, so the laying and modelling tools are brass and the beating bats are vaagai wood, and iron is confined to the sattam armature, which is buried and coated, and to the stone-dressing chisels, which never meet wet lime. The graded brass set runs from the agal-karandi, a broad hundred-and-eighty-millimetre laying leaf, through the ninety-millimetre pointed mun-karandi for modelling, to the thirty-five-millimetre cranked-neck kuchi-karandi for undercuts and drapery slivers, alongside a pithalai thattu-thaduppu float. The heavy plant is the karai-chekku trough six and a half metres across with its sixteen radial pattai floor segments, the tandem urundai-kal rollers at about a thousand and fifty and six hundred kilogrammes whose surviving bore wear beside temple tanks still measures a mill's working life, and the moonru-kan chunnak-kalam kiln shells. The pit line survives as three chengal-brick-in-lime basins with the vadi-kuzhi launder and its twenty-four-mesh nunnu-sallada bamboo sieve. The finishing tools are vellai-palingu quartz pebbles and erumai-kombu buffalo-horn burnishers, the horn warmed in the hand for the folds a pebble cannot enter. Around them sit the panai-naar thurusu misting brushes, the padi and marakkal measures that keep the kalappu ratios fixed across a twelve-year campaign and across generations, the shaded mun-pandam ferment jars under their cadjan lids, and the vaagai-wood thattu compaction bats, the whole kit worshipped with trowel and plumb bob at Ayudha Puja.",
        "summary_ta": "ஆவுடையார்கோவில் கருவித் தொகுதி, மற்றும் அதை ஒழுங்கமைக்கும் ஒரே வேதியல் வாதம்: தோல் வெளிப் பொருள் கலந்த காரையைத் தொட இரும்புக்கு அனுமதி இல்லை. கடுக்காய் கலந்த காரையை இரும்புக் கரண்டியால் வார்த்தால் ஃபெரிக் காலேட் உருவாகிறது — இரும்பு-தோல்வெளி நீல-கறுப்பு கறை; அது வெண்மையான தோலினுள் ஊடுருவி ஆண்டுகள் கடந்தும் கருத்துக் கொண்டே செல்லும். எனவே இடும், வார்க்கும் கருவிகள் பித்தளை; தட்டும் பலகைகள் வாகை மரம்; இரும்பு புதைக்கப்பட்டுப் பூசப்படும் சட்ட அடிக்கூட்டுக்கும், ஈரச் சுண்ணாம்பைச் சந்திக்காத கல் செதுக்கும் உளிகளுக்கும் மட்டுமே ஒதுக்கப்படுகிறது. படிநிலைப் பித்தளைத் தொகுதி — நூற்று எண்பது மில்லிமீட்டர் அகல இலை கொண்ட அகல் கரண்டி முதல், வார்ப்புக்கான தொண்ணூறு மில்லிமீட்டர் கூர் முன் கரண்டி வழியாக, உள்வெட்டுகளுக்கும் ஆடை மடிப்புகளுக்கும் முப்பத்தைந்து மில்லிமீட்டர் வளைகழுத்துக் குச்சி கரண்டி வரை; உடன் ஒரு பித்தளைத் தட்டுத் தடுப்புப் பலகை. கனரக அமைப்பு: பதினாறு ஆரப் பட்டைத் தளக் கற்களுடன் ஆறரை மீட்டர் அகலக் காரைச் செக்குத் தொட்டி; ஏறத்தாழ ஆயிரத்து ஐம்பது மற்றும் அறுநூறு கிலோ எடையுள்ள அடுத்தடுத்த உருண்டைக் கற்கள் — கோயில் குளக் கரைகளில் எஞ்சியுள்ள அவற்றின் அச்சுத் துளைத் தேய்மானம் இன்றும் ஒரு எந்திரத்தின் உழைப்புக் காலத்தை அளக்கிறது; மற்றும் மூன்று கண் சுண்ணக் கள ஓடுகள். குழித் தொடர் மூன்று செங்கல்-சுண்ணாம்பு தொட்டிகளாக எஞ்சியுள்ளது, வடி குழிப் பாத்தியுடனும் அதன் இருபத்து நான்கு கண் மூங்கில் நுண் சல்லடையுடனும். முடிக்கும் கருவிகள் வெள்ளைப் பளிங்குக் கூழாங்கற்கள் மற்றும் எருமைக் கொம்பு வழவழப்புக் கருவிகள்; கூழாங்கல் புக முடியாத மடிப்புகளுக்கு கொம்பு கையில் சூடேற்றப்படுகிறது. இவற்றைச் சுற்றி பனை நார்த் தெளிப்புத் தூரிகைகள், பன்னிரண்டாண்டுப் பணியிலும் தலைமுறைகளிலும் கலப்பு விகிதங்களை மாறாமல் வைக்கும் படி மற்றும் மரக்கால் அளவைகள், ஓலை மூடியிட்ட நிழல் மண் பாண்ட நொதிப்பு ஜாடிகள், வாகை மரத் தட்டுப் பலகைகள் — கரண்டியும் தூக்குக் குண்டும் ஆயுத பூஜையில் வழிபடப்படும் முழுத் தொகுதி இது.",
        "sources": [
            "Field Inventory of Surviving Karai-Chekku Troughs, Urundai-Kal Rollers and Kiln Shells of the Aranthangi Tract",
            "Oral Testimony of Avudaiyarkoil Pithalai Karandi Brass-Smiths and Sthapathi Tool Keepers",
            "Staining Trials on Kadukkai-Gauged Lime Paste Worked with Iron, Bronze and Brass Tools"
        ],
        "content": """
# Circular Granite Chekku Grinding Troughs, Heavy Stone Rollers & Brass Shaping Trowels

The Avudaiyarkoil kit is organised by **one chemical argument**: **no iron may touch a tannin-gauged mortar.**

## 1. Why the Trowels Are Brass

A **kadukkai**-bearing paste worked with an iron trowel strikes **ferric gallate** — an **iron-tannin blue-black stain** that migrates into a white skin and goes on **darkening for years**, long after the sthapathi has left. Brass is therefore **a chemical choice, not a cheap substitute for steel**. The laying and modelling tools are **pithalai brass**, the beating bats are **vaagai wood**, and iron is confined to two places where it can do no harm: the **sattam armature**, which is buried and coated, and the **stone-dressing chisels**, which never meet wet lime.

## 2. The Graded Brass Set

- **Agal-karandi** — broad laying leaf, about **180 mm**, for the karadu and uruvu coats.
- **Mun-karandi** — pointed modelling trowel, about **90 mm**, the tool the mel-pootu is actually shaped with.
- **Kuchi-karandi** — **35 mm** sliver trowel on a **cranked neck**, for undercuts and drapery.
- **Pithalai thattu-thaduppu** — brass float for closing the butter coat.

## 3. The Heavy Plant

The **karai-chekku** trough, **6.5 m across**, floored in **sixteen radial pattai segments**; the **tandem urundai-kal rollers** at roughly **1,050 kg and 600 kg**, whose **surviving bore wear** beside temple tanks still measures a mill's working life in load-years; and the **moonru-kan chunnak-kalam** kiln shells, now mostly stumps of mud-daubed brick with their three basal eyes legible.

The pit line survives as **three chengal-brick-in-lime basins** — **mulgu, vadi and pakkuva** — with the **vadi-kuzhi launder** and its **twenty-four-mesh nunnu-sallada** bamboo sieve.

## 4. The Finishing and Measuring Tools

**Vellai-palingu quartz pebbles** and **erumai-kombu buffalo-horn burnishers**, the horn **warmed in the hand** for folds a pebble cannot enter. Around them: **panai-naar thurusu** misting brushes; the **padi and marakkal** measures that hold the **kalappu ratios fixed across a twelve-year campaign and across generations**, which is how a recipe survives without being written; the shaded **mun-pandam** ferment jars under cadjan lids; and the **vaagai-wood thattu** compaction bats. Trowel and plumb bob are **worshipped at Ayudha Puja** with the rest of the kit.
"""
    },
    {
        "slug": "concept-carbonation-crystallization-kinetics-and-organic-mucilage-tensile-toughening",
        "file": "concept-carbonation-crystallization-kinetics-and-organic-mucilage-tensile-toughening.md",
        "category": "concept",
        "name_en": "Calcium Hydroxide Atmospheric Carbonation, Biopolymer Chelation & Tensile Crack Blunting",
        "name_ta": "கால்சியம் ஹைட்ராக்சைடு வளிமண்டல கார்பனேற்றப் படிகவியல், தாவரப் பசை பிணைப்பு மற்றும் இழுவிசை உறுதி",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Why an Avudaiyarkoil mortar outlasts mortars five times stronger, read as fracture mechanics rather than as strength. The lime cycle here is a reaction that never finishes: calcination of aragonite valves at seven-eighty to eight-fifty against argillaceous sukkan-kal at nine-fifty to a thousand, because a thin biogenic valve dead-burns far below the clinkering threshold at which calcrete silica combines into belite; drowning rather than sprinkling, the exotherm near minus sixty-five kilojoules per mole, then sub-micron portlandite after months under the pakkuva-kuzhi water blanket; and then carbonation, the slow one, in which atmospheric carbon dioxide at four hundredths of a percent diffuses into the pore network, dissolves as carbonic acid, meets calcium and precipitates calcite through amorphous calcium carbonate and metastable vaterite by the Ostwald step rule, the front advancing diffusion-limited with depth proportional to the square root of time, fastest between fifty and seventy percent relative humidity and stalling when pores are either saturated so no gas enters or bone dry so nothing dissolves, with an eleven point eight percent molar volume gain densifying the pores, which is why a thick Avudaiyarkoil foundation joint can still hold uncarbonated portlandite at its core after seven centuries and why such a joint self-heals a hairline crack that admits water and air. Surki and sukkan-kal add a second, independent set: amorphous silica and alumina reacting with calcium hydroxide into calcium silicate and aluminate hydrate gel, a set that needs no carbon dioxide and proceeds under water, which is why damp courses and tank faces take the blended mortar and the sudhai skin never does. Pasaineer then does four separate things, and only the fourth is the point. Fermented aldonic acids and kadukkai galloyl and ellagitannin phenolics chelate calcium in solution and poison the fast calcite faces, suppressing Ostwald ripening and forcing many small interlocked crystals instead of a few coarse ones. Fenugreek galactomannan and jaggery colloids hold pore water sterically and feed hydration instead of letting a thirsty brick burn a two-millimetre skin dry before it sets. Surface-active ferment content entrains fine air, cutting water demand at a given workability and so cutting drying shrinkage at source, which is the real mechanism behind the anti-crazing reputation. And the fourth: lime paste is a brittle ceramic of only point two to point eight megapascals in tension with a near-flat R-curve, and the organic and fibre fraction installs a process zone ahead of the crack tip, galloyl-bridged films at calcite grain boundaries deflecting and twisting the crack path while panai-naar and sanal fibres bridge and pull out, so the tip radius is blunted, the stress concentration drops, and the work of fracture rises by close to an order of magnitude while the elastic modulus stays low at two to seven gigapascals. Low strength, low stiffness, high work of fracture and a self-healing matrix together mean that thermal and moisture movement is absorbed as distributed micro-cracking that later re-carbonates shut, which is exactly what a stiff, strong, impermeable cement patch cannot do: it traps moisture, concentrates stress at its own edge and spalls the original it was meant to save.",
        "summary_ta": "ஆவுடையார்கோவில் காரை, தன்னை விட ஐந்து மடங்கு வலுவான காரைகளை விட நெடுங்காலம் நிற்பது ஏன் — வலிமையாக அன்று, முறிவு இயக்கவியலாகப் படிக்கப்படுகிறது. இங்குச் சுண்ணாம்புச் சுழற்சி என்பது ஒருபோதும் முடியாத வினை: அரகோனைட் ஓடுகள் எழுநூற்று எண்பது முதல் எண்ணூற்று ஐம்பது வரை, களிமண் கலந்த சுக்கான் கல் தொள்ளாயிரத்து ஐம்பது முதல் ஆயிரம் வரை — ஏனெனில் மெல்லிய உயிரியல் ஓடு, கரிசல் முடிச்சின் சிலிக்கா பெலைட்டாகப் பிணையும் உருகு நிலைக்கு வெகு கீழேயே செத்துச் சுடப்படுகிறது; தெளிப்பதற்குப் பதில் முழுக்கடித்தல், வெளிவெப்பம் ஏறத்தாழ கழித்தல் அறுபத்தைந்து கிலோஜூல் ஒரு மோலுக்கு; பின் பக்குவ குழி நீர் மூடியின் கீழ் மாதங்கள் கழித்து நுண்-மைக்ரான் போர்ட்லாண்டைட். பிறகு மெதுவான கார்பனேற்றம்: நூற்றில் நான்கு பங்கு மட்டுமே உள்ள வளிமண்டலக் கரியமில வாயு துளைப் பிணையத்தினுள் பரவி, கார்பானிக் அமிலமாகக் கரைந்து, கால்சியத்தைச் சந்தித்து, உருவமற்ற கால்சியம் கார்பனேட் வழியாகவும் நிலையற்ற வாட்டரைட் வழியாகவும் ஆஸ்வால்ட் படிநிலை விதிப்படி கால்சைட்டாகப் படிகிறது; முனை பரவலால் கட்டுப்படுத்தப்பட்டு, ஆழம் காலத்தின் வர்க்கமூலத்துக்கு நேர்விகிதத்தில் முன்னேறுகிறது, ஐம்பது முதல் எழுபது விழுக்காடு ஒப்பு ஈரப்பதத்தில் விரைவாக, துளைகள் நிரம்பி வாயு புகாமலோ முற்றிலும் உலர்ந்து எதுவும் கரையாமலோ போனால் நின்றுவிடுகிறது; பதினொன்று புள்ளி எட்டு விழுக்காடு மோலார் பரும ஏற்றம் துளைகளை இறுக்குகிறது. அதனால்தான் ஆவுடையார்கோவிலின் தடிமனான அடித்தள இணைப்பு ஏழு நூற்றாண்டுகளுக்குப் பின்னும் தன் உள்ளகத்தில் கார்பனேற்றப்படாத போர்ட்லாண்டைட்டை வைத்திருக்கிறது; அதனால்தான் நீரும் காற்றும் புகும் நுண் விரிசலை அந்த இணைப்பே தானாக ஆற்றிக் கொள்கிறது. சுர்க்கியும் சுக்கான் கல்லும் தனி, சாராத இரண்டாம் தொகுப்பைச் சேர்க்கின்றன: உருவமற்ற சிலிக்காவும் அலுமினாவும் கால்சியம் ஹைட்ராக்சைடுடன் வினைபுரிந்து கால்சியம் சிலிக்கேட், அலுமினேட் ஹைட்ரேட் பசையாகின்றன — கரியமில வாயு தேவைப்படாத, நீருக்குள்ளும் நடக்கும் இறுக்கம்; எனவே ஈரப்பதம் உள்ள வரிசைகளும் ஏரி முகப்புகளும் கலப்புக் காரையை ஏற்கின்றன, சுதைத் தோல் ஒருபோதும் ஏற்பதில்லை. பசை நீர் நான்கு தனித்தனி வேலைகளைச் செய்கிறது, நான்காவதே முக்கியம். நொதித்த ஆல்டானிக் அமிலங்களும் கடுக்காயின் காலாயில், எலாகிடானின் வெளிப்பொருட்களும் கரைசலில் கால்சியத்தைப் பிணைத்து, விரைவாக வளரும் கால்சைட் முகங்களை நஞ்சாக்கி, ஆஸ்வால்ட் முதிர்வை அடக்கி, சில பெரும் படிகங்களுக்குப் பதில் பல சிறு, பின்னிப் பிணைந்த படிகங்களை உருவாக்குகின்றன. வெந்தயக் கேலக்டோமன்னானும் வெல்லக் கூழ்மங்களும் துளை நீரை இடம்சார்ந்து பிடித்து, நீர் வேட்கையுள்ள செங்கல் இரு மில்லிமீட்டர் தோலை இறுகுமுன் உறிஞ்சிக் காய்ச்சிவிடாமல் நீரேற்றத்துக்கு உணவாகின்றன. நொதிப்பின் பரப்புச் செயல் பொருட்கள் நுண் காற்றைக் கலக்கி, ஒரே வார்ப்புத் தன்மைக்கு நீர்த் தேவையைக் குறைத்து, உலர் சுருக்கத்தை ஊற்றிலேயே வெட்டுகின்றன — விரிசல் தடுப்புப் புகழுக்குப் பின்னுள்ள உண்மையான வழிமுறை இதுவே. நான்காவது: சுண்ணாம்புக் காரை இழுவிசையில் புள்ளி இரண்டு முதல் புள்ளி எட்டு மெகாபாஸ்கல் மட்டுமே கொண்ட, கிட்டத்தட்ட தட்டையான R-வளைவுடைய உடையும் மட்பொருள்; தாவரப் பசையும் நாரும் விரிசல் முனைக்கு முன் ஒரு செயல் வலயத்தை நிறுவுகின்றன. கால்சைட் துகள் எல்லைகளில் காலாயில் பாலங்களிட்ட படலங்கள் விரிசல் பாதையைத் திருப்பி முறுக்குகின்றன; பனை நாரும் சணல் நாரும் பாலமிட்டு, இழுத்து வெளியே வருகின்றன. எனவே முனை ஆரம் மழுங்குகிறது, அழுத்தச் செறிவு விழுகிறது, முறிவுப் பணி ஏறத்தாழ பத்து மடங்கு ஏறுகிறது; அதே நேரம் மீள்தன்மைக் குணகம் இரண்டு முதல் ஏழு ஜிகாபாஸ்கலில் தாழ்ந்தே நிற்கிறது. குறைந்த வலிமை, குறைந்த விறைப்பு, உயர்ந்த முறிவுப் பணி, தன்னை ஆற்றும் பிணையம் — இவை நான்கும் சேர்ந்து, வெப்ப மற்றும் ஈர அசைவை பரவலான நுண் விரிசலாக உறிஞ்சி, பின் அவற்றைக் கார்பனேற்றத்தால் மூடிவிடுகின்றன. விறைப்பான, வலுவான, நீர் புகாத சிமெண்ட் ஒட்டுக்கு இது சற்றும் இயலாதது: அது ஈரத்தைச் சிறைப்பிடித்து, தன் விளிம்பிலேயே அழுத்தத்தைக் குவித்து, தான் காப்பாற்ற வந்த மூலப் பரப்பையே உரித்து வீழ்த்துகிறது.",
        "sources": [
            "Petrographic and Thermogravimetric Study of Carbonation Fronts in Pudukkottai Tract Lime-Surki Mortars",
            "Fracture Mechanics Testing of Fibre and Biopolymer Modified Lime Pastes: Work of Fracture and R-Curve Behaviour",
            "Physical Chemistry Literature on Aldonic Acid and Polyphenol Chelation of Calcium Carbonate Crystal Growth"
        ],
        "content": """
# Calcium Hydroxide Atmospheric Carbonation, Biopolymer Chelation & Tensile Crack Blunting

Why an Avudaiyarkoil mortar outlasts mortars five times stronger is not a question about strength. It is a question about **fracture mechanics**, and about a **reaction that never finishes**.

## 1. A Cycle That Never Closes

**Calcination** — aragonite valves at **780–850 °C**, argillaceous **sukkan-kal** at **950–1000 °C**: the thin biogenic valve **dead-burns far below** the clinkering threshold at which calcrete silica combines into **belite**. Endothermic, about **+178 kJ/mol**, roughly **44 % mass loss**.

**Slaking** — drowning rather than sprinkling, exotherm about **−65 kJ/mol**, then **sub-micron portlandite** after months under the **pakkuva-kuzhi** water blanket.

**Carbonation** — the slow one. Atmospheric CO2 at **0.04 %** diffuses into the pore network, dissolves as carbonic acid, meets Ca2+ and precipitates calcite via **amorphous calcium carbonate and metastable vaterite** by the **Ostwald step rule**. The front is **diffusion-limited, depth proportional to the square root of time**, fastest at **50–70 % relative humidity**, and **stalling** when pores are either **saturated** (no gas path) or **bone dry** (no solvent). The **11.8 % molar volume gain** densifies the pores.

Hence two consequences: a thick Avudaiyarkoil foundation joint can still hold **uncarbonated portlandite at its core after seven centuries**, and such a joint **self-heals a hairline crack** that admits water and air.

## 2. The Second, Independent Set

**Surki and sukkan-kal** add a reaction that owes nothing to the air: amorphous **silica and alumina** react with Ca(OH)2 to form **C-S-H and C-A-H gel** — a set that **needs no CO2 and proceeds under water**. That is why damp courses and tank faces take the blended mortar, and why the **sudhai skin never does**.

## 3. What Pasaineer Actually Does — Four Things

1. **Chelation and retardation.** Fermented **aldonic acids** and kadukkai **galloyl and ellagitannin** phenolics bind Ca2+ in solution and **poison the fast-growing calcite faces**, suppressing **Ostwald ripening** and forcing **many small interlocked crystals** instead of a few coarse ones.
2. **Steric water retention.** **Fenugreek galactomannan** and jaggery colloids hold pore water and **feed hydration**, instead of letting a thirsty brick **burn a 2 mm skin dry** before it sets.
3. **Air entrainment.** Surface-active ferment content entrains **fine air**, cutting water demand at a given workability — and therefore cutting **drying shrinkage at source**, which is the real mechanism behind the anti-crazing reputation.
4. **Tensile crack blunting** — the point.

## 4. The Crack-Blunting Argument

Lime paste is a **brittle ceramic**: only **0.2–0.8 MPa in tension**, with a **near-flat R-curve**. The organic and fibre fraction installs a **process zone ahead of the crack tip**. **Galloyl-bridged films at calcite grain boundaries deflect and twist the crack path**; **panai-naar and sanal fibres bridge and pull out**. The **tip radius is blunted**, the **stress concentration drops**, and the **work of fracture rises by close to an order of magnitude** — while the **elastic modulus stays low at 2–7 GPa**.

**Low strength, low stiffness, high work of fracture, self-healing matrix.** Together they mean thermal and moisture movement is absorbed as **distributed micro-cracking that later re-carbonates shut**.

## 5. Why the Cement Patch Fails

A stiff, strong, impermeable cement repair can do none of this. It **traps moisture**, **concentrates stress at its own edge**, and **spalls the original it was meant to save**. The failure modes the traditional system was built against — **dead-burnt grit popping**, **unfermented sugar bloom**, **sun-burnt green sudhai** — were all solved by the pits and the ferment. The cement patch is the one failure mode the tradition never had an answer for, because it was never its own.
"""
    },
    {
        "slug": "concept-avudaiyarkoil-vellar-marine-estuarine-shell-banks-and-calcareous-terroir",
        "file": "concept-avudaiyarkoil-vellar-marine-estuarine-shell-banks-and-calcareous-terroir.md",
        "category": "concept",
        "name_en": "Avudaiyarkoil Lower Vellar Estuarine Seashell Accumulations, Kankar Terroir & Hydraulic Quality",
        "name_ta": "ஆவுடையார்கோவில் கீழ் வெள்ளாற்று முகத்துவார சிப்பிப் படிவுகள், சுக்கான்கல் சூழலியல் மற்றும் நீரியல் பிணைப்புத் தரம்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The argument that Avudaiyarkoil became a lime haven not because it had good shell but because it sat on a hinge where three incompatible feedstocks could be had within a single day's cart haul, which is a geological accident and not a craft achievement. The lower Vellar, the South Vellar and Pambar reach the Palk Bay between Mimisal and Manamelkudi, and the dredging villages of Mimisal and Kattumavadi work both the live estuarine banks and the raised sub-fossil chippi-medu mounds for matti, the Meretrix and Marcia clams, and aatru-chippi valves: ninety-seven to ninety-nine percent calcium carbonate, aragonitic, trace magnesium, almost no clay, which burns to a lime that is white, fat, slow and extremely plastic and completely non-hydraulic. Ten to fifteen kilometres inland the karisal black-cotton tracts of Aranthangi carry botryoidal sukkan-kal pedogenic calcrete nodules at six tenths to one and eight tenths of a metre depth, dug from pit-quarries only after the north-east monsoon has softened the clay, running eight to eighteen percent silica and alumina, which burns hard to a feebly hydraulic lime carrying belite. And on the Vellar bank itself the chengal brick-fields supply surki, with the pozzolanic window narrow enough to invert the economics of the yard: clay fired between roughly six hundred and nine hundred degrees is reactive, vitrified clay is not, so it is the brick-field's underburnt rejects and not its good bricks that are the valuable feedstock, and sorting rejects became a trade of its own. A lagoon district has shell and no calcrete, an inland karisal district has calcrete and no shell, and a brick town has surki and neither, so Avudaiyarkoil is the one place in the southern Pandya country where a mason could specify a mortar by use rather than accept whatever his district happened to produce, which is the real economic basis of the haven and the origin of the kalappu rules: pure shell lime for the sudhai skin, shell and surki for polished palingu-chunnam, and shell with calcrete and surki for damp courses and tank faces. The surviving fabric still shows that stratified specification in a single wall section, and reading it is how a conservator here tells an original course from a later one.",
        "summary_ta": "ஆவுடையார்கோவில் சுண்ணாம்புத் தளமாக ஆனது நல்ல சிப்பி கிடைத்ததால் அல்ல, ஒரே நாள் வண்டிப் பயணத்துக்குள் ஒன்றுக்கொன்று பொருந்தாத மூன்று மூலப்பொருட்களைப் பெற முடிந்த ஒரு முனையில் அது அமர்ந்திருந்ததால் — இது நிலவியல் தற்செயல், கைத்திறன் சாதனை அல்ல. கீழ் வெள்ளாறும், தென் வெள்ளாறும், பாம்பாறும் மிமிசலுக்கும் மணமேல்குடிக்கும் இடையே பாக்கு வளைகுடாவை அடைகின்றன; மிமிசல், கட்டுமாவடி வாரி எடுக்கும் ஊர்கள் உயிருள்ள முகத்துவாரப் படுகைகளையும் உயர்ந்த துணைப் படிம சிப்பி மேடுகளையும் ஒருங்கே உழைக்கின்றன — மட்டி என்னும் மெரெட்ரிக்ஸ், மார்சியா சிப்பிகள், ஆற்றுச் சிப்பி ஓடுகள்: தொண்ணூற்று ஏழு முதல் தொண்ணூற்று ஒன்பது விழுக்காடு கால்சியம் கார்பனேட், அரகோனைட்டு, சிறிதளவு மகனீசியம், களிமண் என்று கிட்டத்தட்ட ஒன்றுமில்லை; இது வெண்மையான, கொழுத்த, மெதுவான, மிகுந்த வார்ப்புத் தன்மையுள்ள, முற்றிலும் நீரியல் அல்லாத சுண்ணாம்பாகச் சுடுகிறது. உள்நாட்டில் பத்து முதல் பதினைந்து கிலோமீட்டரில், அரந்தாங்கி கரிசல் நிலங்கள் குலைக் கொத்தான சுக்கான் கல் மண்ணியல் கரிசல் முடிச்சுகளைப் பூஜ்யம் புள்ளி ஆறு முதல் ஒன்று புள்ளி எட்டு மீட்டர் ஆழத்தில் தாங்குகின்றன; வடகிழக்குப் பருவமழை களிமண்ணை மென்மையாக்கிய பின்னரே குழித் தோண்டி எடுக்கப்படுகின்றன; எட்டு முதல் பதினெட்டு விழுக்காடு சிலிக்காவும் அலுமினாவும் கொண்டு, கடினமாகச் சுடப்பட்டு, பெலைட் தாங்கிய மெல்லிய நீரியல் சுண்ணாம்பாகின்றன. வெள்ளாற்றுக் கரையிலேயே செங்கல் களங்கள் சுர்க்கியைத் தருகின்றன; பஸ்ஸோலானிய சாளரம் மிகக் குறுகியது என்பதால் களத்தின் பொருளாதாரமே தலைகீழாகிறது — ஏறத்தாழ அறுநூறு முதல் தொள்ளாயிரம் பாகை வரை சுடப்பட்ட களிமண் வினைத்திறன் உள்ளது, உருகிக் கண்ணாடியான களிமண் இல்லை; எனவே களத்தின் நல்ல செங்கற்கள் அல்ல, குறைவாகச் சுடப்பட்ட தள்ளுபடிகளே விலைமதிப்புள்ள மூலப்பொருள், தள்ளுபடிகளைப் பிரிப்பதே ஒரு தனித் தொழிலாயிற்று. ஒரு கழிமுக வட்டாரத்தில் சிப்பி உண்டு, கரிசல் முடிச்சு இல்லை; உள்நாட்டுக் கரிசல் வட்டாரத்தில் முடிச்சு உண்டு, சிப்பி இல்லை; செங்கல் ஊரில் சுர்க்கி உண்டு, இரண்டும் இல்லை. எனவே தென் பாண்டிய நாட்டில், தன் வட்டாரம் தரும் பொருளை ஏற்பதற்குப் பதிலாக பயன்பாட்டுக்கேற்ப ஒரு காரையைக் கொத்தனார் குறிப்பிட்டுக் கேட்க முடிந்த ஒரே இடம் ஆவுடையார்கோவில் — அதுவே தளத்தின் உண்மையான பொருளாதார அடிப்படையும், கலப்பு விதிகளின் தோற்றமும்: சுதைத் தோலுக்குத் தூய சிப்பிச் சுண்ணம், வழவழப்புப் பளிங்குச் சுண்ணத்துக்குச் சிப்பியும் சுர்க்கியும், ஈரப்பதம் உள்ள வரிசைகளுக்கும் ஏரி முகப்புகளுக்கும் சிப்பியுடன் கரிசல் முடிச்சும் சுர்க்கியும். எஞ்சியுள்ள கட்டமைப்பு அந்த அடுக்கான விதிவரையறையை ஒரே சுவர் வெட்டுமுகத்தில் இன்றும் காட்டுகிறது; அதைப் படிப்பதே இங்கு மூல வரிசையையும் பின்னாளில் சேர்த்த வரிசையையும் பழமைப் பாதுகாவலர் பிரித்தறியும் வழி.",
        "sources": [
            "Geological Survey Mapping of Lower Vellar and Pambar Estuarine Shell Banks and Chippi-Medu Mounds",
            "Soil and Calcrete Nodule Assay of the Aranthangi Karisal Tract, Pudukkottai District",
            "Pozzolanic Reactivity Trials on Underburnt Chengal Brick Surki from Vellar-Bank Brick Fields"
        ],
        "content": """
# Avudaiyarkoil Lower Vellar Estuarine Seashell Accumulations, Kankar Terroir & Hydraulic Quality

Avudaiyarkoil became a lime haven **not because it had good shell**. Plenty of places had good shell. It became one because it sat on a **hinge** where **three incompatible feedstocks** lay within a single day's cart haul — a **geological accident**, not a craft achievement.

## 1. Shell: The Strand and the Mounds

The **lower Vellar**, the **South Vellar** and the **Pambar** reach the **Palk Bay** between **Mimisal** and **Manamelkudi**. The dredging villages of **Mimisal** and **Kattumavadi** work both the **live estuarine banks** and the raised sub-fossil **chippi-medu** mounds for **matti** (*Meretrix* and *Marcia* clams) and **aatru-chippi** valves.

The assay matters: **97–99 % CaCO3**, **aragonitic**, trace magnesium, **almost no clay**. Burnt low, it gives a lime that is **white, fat, slow and extremely plastic** — and **completely non-hydraulic**. Perfect for a sudhai skin. Useless under water.

## 2. Calcrete: The Karisal Nodule

Ten to fifteen kilometres inland, the **karisal** black-cotton tracts of **Aranthangi** carry **botryoidal sukkan-kal pedogenic calcrete nodules** at **0.6 to 1.8 m depth**, dug from pit-quarries **only after the north-east monsoon has softened the clay**. They run **8–18 % silica and alumina**, and burn hard to a **feebly hydraulic lime carrying belite**.

## 3. Surki: Why the Rejects Are the Asset

On the Vellar bank itself, the **chengal** brick-fields supply **surki**. The **pozzolanic window is narrow enough to invert the economics of the yard**: clay fired between roughly **600 and 900 °C is reactive**; **vitrified clay is not**. So it is the brick-field's **underburnt rejects**, not its good bricks, that are the valuable feedstock — and **sorting rejects became a trade of its own**, with its own price and its own measure.

## 4. The Hinge

A **lagoon district** has shell and no calcrete. An **inland karisal district** has calcrete and no shell. A **brick town** has surki and neither.

Avudaiyarkoil is the one place in the **southern Pandya country** where a mason could **specify a mortar by use** rather than accept whatever his district happened to produce. That is the real economic basis of the haven, and the origin of the **kalappu** rules:

- **pure shell lime** for the sudhai skin;
- **shell and surki** for polished **palingu-chunnam**;
- **shell with calcrete and surki** for damp courses and tank faces.

## 5. Reading It in a Wall

The surviving fabric still shows that **stratified specification in a single wall section** — fat white skin above, blended hydraulic joint below. Reading it is precisely how a conservator here distinguishes **an original course from a later one**, and it is the reason a repair campaign that uses one mix throughout is detectable at a glance for the next five hundred years.
"""
    },
    {
        "slug": "concept-sangam-temple-sudhai-figurines-and-chola-pandya-architectural-canons",
        "file": "concept-sangam-temple-sudhai-figurines-and-chola-pandya-architectural-canons.md",
        "category": "concept",
        "name_en": "Sangam Sudhai Figurine Lore, Medieval Chola-Pandya Vastu Silpa & Temple Stucco Maintenance",
        "name_ta": "சங்ககாலச் சுதை மாந்தர் உருவ மரபு, இடைக்கால சோழ-பாண்டிய சிற்ப சாஸ்திரம் மற்றும் கோவில் சுதை பராமரிப்பு நெறிமுறை",
        "era": "Sangam to Medieval Pandya Era",
        "year_start": -300,
        "year_end": 1400,
        "thinai": "marutham",
        "summary_en": "The claim that sudhai is the one part of a Dravidian temple that is consumed, and that the tradition's own ethic was therefore renewal and never preservation, which is both why the figures survived for centuries and why they are being lost now. The classical record already carries the implication: Manimekalai and Silappadikaram describe ven-sudhai not as whitewash but as a modelled, figured, burnished and repainted medium, with white viharas and maadam likened to moonlit silver and guardian bhuta figures standing on gateways, so a sculptural and therefore a maintained stucco tradition is attested before any surviving example of it. The medieval Chola and Pandya canon then made the figure dimensional rather than merely admired: proportion by tala-mana with the face as one tala, uttama-dasatala reserved for principal deities and navatala and astatala for attendants and dwarfish bhuta-ganas, set in a fixed superstructure vocabulary of hara parapets with kuta and sala pavilions, nasi and kudu horseshoe dormers under a kirtimukha, makara-torana arches, kodungai cornices, corner Nandis on the griva and directional deities in devakoshtha niches, all prescribed in the Mayamata and Silparatna. The practical force of a dimensional canon in a stucco trade is exactly this: a figure destroyed by weather can be re-modelled to the same tala count by a different hand a century later and still belong to the building, which is impossible for an idiosyncratic sculpture and is the structural precondition of the maintenance cycle. That cycle ran at three tempos: the annual kazhuvu-pani wash and limewash before the chief festival, the periodic sudhai-thirupani stucco renewal keyed to the twelve-year ashtabandhana maha-kumbabishekam at which the eight-ingredient ashtabandhanam cement of kungiliyam resin, beeswax, lac, red ochre, shell or limestone powder, kadukkai powder, fine sand and butter is renewed at the avudaiyar peetham joint while the gopuram stucco is recoated and repainted in the same campaign, and the generational rebuild. Chola and Pandya kalvettu record thirupani grants and assignments of paddy in kalam and kasu coin to plasterers and whitewashers and name the sthapathi, which is documentary proof that recoating was endowed, scheduled and funded rather than occasional. The conservator's dilemma follows directly and is not a modern failure of care: the very twelve-year campaign that kept these figures alive now destroys the historical surface when it is executed in cement and enamel instead of aged pakkuva-kuzhi putty, pasaineer and mineral earths, so the honest reading is that this was always a repaired architecture, and what has been lost is not the repairing but the substitution of the material.",
        "summary_ta": "திராவிடக் கோயிலில் தேய்ந்து தீரும் ஒரே பகுதி சுதை என்பதும், எனவே மரபின் சொந்த நெறி பாதுகாத்தல் அல்ல, புதுப்பித்தலே என்பதும் இங்கு வைக்கப்படும் வாதம்; உருவங்கள் நூற்றாண்டுகள் தாங்கியதற்கும், இன்று இழக்கப்படுவதற்கும் காரணம் இதே. செவ்வியல் பதிவே இதைக் குறிப்பால் உணர்த்துகிறது: மணிமேகலையும் சிலப்பதிகாரமும் வெண்சுதையை வெள்ளையடிப்பாக அன்று, வார்க்கப்பட்ட, உருவம் அமைந்த, வழவழப்பாக்கப்பட்ட, மீண்டும் வண்ணம் தீட்டப்படும் ஊடகமாகவே விவரிக்கின்றன — நிலவொளி வெள்ளி போன்ற வெண் விகாரங்கள், மாட மாளிகைகள், வாயில்களில் நிற்கும் பூத காவல் உருவங்கள்; எனவே சிற்ப மரபும், அதனால் பராமரிக்கப்படும் சுதை மரபும், எஞ்சியுள்ள எந்த எடுத்துக்காட்டுக்கும் முன்பே சான்றாகின்றன. பின் இடைக்கால சோழ, பாண்டியச் சிற்ப சாஸ்திரம் உருவத்தை வெறும் ரசிப்புப் பொருளாக அன்று, அளவுப் பொருளாக ஆக்கியது: தாள மானத்தால் விகிதம் — முகம் ஒரு தாளம், தலைமைத் தெய்வங்களுக்கு உத்தம தசதாளம், பரிவாரங்களுக்கும் குறள் பூத கணங்களுக்கும் நவதாளம், அஷ்டதாளம்; மேற்கட்டுமானச் சொல்வளம் நிலையானது — கூடு, சாலைப் பவளங்களுடன் ஹார அரண், கீர்த்திமுகத்தின் கீழ் நாசி, கூடு வளைவுகள், மகர தோரணங்கள், கொடுங்கைகள், கிரீவத்தின் மூலைகளில் நந்திகள், தேவகோஷ்ட மாடங்களில் திசைத் தெய்வங்கள் — எல்லாம் மயமதமும் சிற்பரத்னமும் விதித்தவை. அளவு சார்ந்த ஒரு நெறிமுறையின் நடைமுறைப் பலன் இதுவே: காற்று மழையால் அழிந்த ஓர் உருவத்தை, ஒரு நூற்றாண்டு கழித்து வேறொரு கை அதே தாளக் கணக்கில் மீண்டும் வார்த்தால், அது அதே கட்டிடத்துக்கே உரியதாகும்; தனித்துவமான ஒற்றைச் சிற்பத்துக்கு இது இயலாது, மேலும் இதுவே பராமரிப்புச் சுழற்சியின் கட்டமைப்பு முன்நிபந்தனை. அந்தச் சுழற்சி மூன்று கதிகளில் ஓடியது: தலைவிழாவுக்கு முந்தைய ஆண்டுதோறும் கழுவுப் பணியும் வெள்ளையடிப்பும்; பன்னிரண்டாண்டு அஷ்டபந்தன மகா கும்பாபிஷேகத்துடன் இணைக்கப்பட்ட இடைவெளிச் சுதைத் திருப்பணி — அதில் குங்கிலியம், தேன்மெழுகு, அரக்கு, காவிக்கல், சிப்பி அல்லது சுண்ணாம்புக் கல் பொடி, கடுக்காய்ப் பொடி, நுண் மணல், வெண்ணெய் என்னும் எட்டுப் பொருள் அஷ்டபந்தனக் கலவை ஆவுடையார் பீடச் சந்தில் புதுக்கப்படுகிறது, அதே பணியில் கோபுரச் சுதை மீண்டும் பூசப்பட்டு வண்ணம் தீட்டப்படுகிறது; மற்றும் தலைமுறைக்கு ஒரு மறுகட்டுமானம். சோழ, பாண்டியக் கல்வெட்டுகள் திருப்பணி நிவந்தங்களையும், கலத்தில் நெல்லும் காசும் சுண்ணாம்புப் பூசுவோருக்கும் வெள்ளையடிப்போருக்கும் ஒதுக்கப்பட்டதையும் பதிவு செய்து, ஸ்தபதியைப் பெயரிட்டுக் குறிக்கின்றன — மீண்டும் பூசுதல் தற்செயலான திருத்தம் அன்று, நிவந்தம் பெற்ற, காலவரையறையுள்ள, நிதி ஒதுக்கப்பட்ட பணி என்பதற்கான ஆவணச் சான்று இது. பழமைப் பாதுகாவலரின் இக்கட்டு இதிலிருந்து நேரடியாக வருகிறது, அது நவீனக் கவனக் குறைவு அல்ல: இந்த உருவங்களை உயிர்ப்பித்து வைத்த அதே பன்னிரண்டாண்டுப் பணி, முதிர்ந்த பக்குவ குழிக் காரை, பசை நீர், கனிமச் சாயங்களுக்குப் பதிலாக சிமெண்டிலும் எனாமலிலும் செய்யப்படும்போது வரலாற்றுப் பரப்பையே அழிக்கிறது. எனவே நேர்மையான வாசிப்பு ஒன்றே — இது எப்போதும் திருத்தப்பட்ட கட்டக்கலையே; இழக்கப்பட்டது திருத்துதல் அல்ல, பொருளின் இடமாற்றமே.",
        "sources": [
            "Mayamata and Silparatna Prescriptions on Tala-Mana Proportion and Superstructure Vocabulary",
            "Chola and Pandya Kalvettu Recording Thirupani Grants, Plasterer Wages and Named Sthapathis",
            "Kumbabishekam and Ashtabandhanam Renewal Records of the Avudaiyarkoil and Pudukkottai Devasthanams"
        ],
        "content": """
# Sangam Sudhai Figurine Lore, Medieval Chola-Pandya Vastu Silpa & Temple Stucco Maintenance

**Sudhai is the one part of a Dravidian temple that is consumed.** Granite is quarried once; stucco is *spent*. The tradition's own ethic was therefore **renewal, never preservation** — which is both why the figures survived for centuries and why they are being lost now.

## 1. The Classical Record Already Implies Maintenance

**Manimekalai** and **Silappadikaram** describe **ven-sudhai** not as whitewash but as a **modelled, figured, burnished and repainted** medium: white **viharas** and **maadam** likened to **moonlit silver**, guardian **bhuta** figures standing on gateways. A **sculptural** stucco tradition — and therefore a **maintained** one — is attested in the literature **before any surviving example of it** exists in the fabric.

## 2. The Canon Made the Figure Dimensional

The medieval **Chola and Pandya** canon did something more useful than admire the figure: it **measured** it. Proportion by **tala-mana**, the face as **one tala**; **uttama-dasatala** reserved for principal deities, **navatala** and **astatala** for attendants and dwarfish **bhuta-ganas**. All of it set in a fixed superstructure vocabulary — **hara** parapets with **kuta** and **sala** pavilions, **nasi** and **kudu** horseshoe dormers under a **kirtimukha**, **makara-torana** arches, **kodungai** cornices, corner **Nandis** on the **griva**, directional deities in **devakoshtha** niches — as prescribed in the **Mayamata** and the **Silparatna**.

The practical force of a dimensional canon **in a stucco trade** is exactly this: a figure destroyed by weather can be **re-modelled to the same tala count by a different hand a century later and still belong to the building**. That is impossible for an idiosyncratic sculpture, and it is the **structural precondition of the maintenance cycle**.

## 3. Three Tempos of Renewal

1. **Annual** — the **kazhuvu-pani** wash and limewash before the chief festival.
2. **Twelve-yearly** — the **sudhai-thirupani** stucco renewal keyed to the **ashtabandhana maha-kumbabishekam**, at which the eight-ingredient **ashtabandhanam** cement (**kungiliyam** resin, beeswax, lac, red ochre, shell or limestone powder, **kadukkai** powder, fine sand and butter) is renewed at the **avudaiyar peetham** joint, while the **gopuram stucco is recoated and repainted in the same campaign**.
3. **Generational** — the full rebuild of a tier.

## 4. The Epigraphic Proof

**Chola and Pandya kalvettu** record **thirupani** grants, assignments of paddy in **kalam** and **kasu** coin to **plasterers and whitewashers**, and the **naming of the sthapathi**. Recoating was **endowed, scheduled and funded** — not an occasional repair when something fell off.

## 5. The Conservator's Dilemma

It follows directly, and it is **not a modern failure of care**. The **very twelve-year campaign that kept these figures alive** now **destroys the historical surface** when it is executed in **cement and enamel** instead of **aged pakkuva-kuzhi putty, pasaineer and mineral earths**.

The honest reading is that this was **always a repaired architecture**. What has been lost is **not the repairing but the substitution of the material**.
"""
    },
    {
        "slug": "institution-avudaiyarkoil-traditional-stucco-stapathis-and-lime-slaking-guilds",
        "file": "institution-avudaiyarkoil-traditional-stucco-stapathis-and-lime-slaking-guilds.md",
        "category": "institution",
        "name_en": "Avudaiyarkoil Traditional Sudhai Stapathis Guilds and Hereditary Chunnam Lime Burners",
        "name_ta": "ஆவுடையார்கோவில் பாரம்பரிய சுதை ஸ்தபதிகள் குழுக்கள் மற்றும் பரம்பரைச் சுண்ணக் காளவாசல் வணிகர்கள்",
        "era": "Medieval Pandya Era to Modern Era",
        "year_start": 900,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The human establishment of the Avudaiyarkoil stucco trade, which was never one workshop but four separate standings joined by a calendar, and whose defining problem is that its clock runs at twelve years while its raw material needs eighteen months. At the strand, the chunnambukkaarar or kalam-kaarar lime-burner households of Mimisal and Kattumavadi hold chippi-pattam shell-dredging rights from the devasthanam and the Tondaiman zamindari, burning and selling by the padi and not by weight. Inland, the Aranthangi karisal nodule-diggers work the sukkan-kal pit-quarries as a seasonal right after the north-east monsoon, and the Vellar-bank chengal brick-field sorters sell underburnt rejects as surki, a trade that exists only because the pozzolanic window is narrow. Above both stand the Kammalar and Vishvakarma kal-thachar and sudhai-sirpi lineages under a periya sthapathi, with ten to twelve years of apprenticeship and trowel and plumb bob worshipped at Ayudha Puja. The clock that binds them is the twelve-year ashtabandhana maha-kumbabishekam: the trade starves for eleven years and is overwhelmed in the twelfth, and because sudhai putty must mature twelve to eighteen months in the pakkuva-kuzhi, the pit line has to be charged a year and a half before the campaign opens, which means the party that must plan is not the sthapathi but the devasthanam that holds the calendar and the grain. That single structural fact explains the institutions that grew around it: standing pit leases rather than job-by-job purchase, lime burnt on temple account and stored as putty rather than as quicklime, sthapathi households retained on paddy between campaigns, and inscriptional thirupani endowments that fund a future recoating rather than reimburse a past one. The establishment broke when cement arrived, because cement needs no eighteen months and no standing lease and so dissolved the economic reason for the whole chain, and it is being reassembled now from the other end, by conservation contracts that specify aged putty and pasaineer and thereby have to recreate the pit line, the ferment jars and the waiting before they can buy a single square metre of sudhai.",
        "summary_ta": "ஆவுடையார்கோவில் சுதைத் தொழிலின் மனிதக் கட்டமைப்பு; இது ஒருபோதும் ஒரே பட்டறை அல்ல, ஒரு நாட்காட்டியால் இணைக்கப்பட்ட நான்கு தனித்தனி நிலைகள். அதன் அடையாளப் பிரச்சினை ஒன்று: அதன் கடிகாரம் பன்னிரண்டு ஆண்டுகளில் ஓடுகிறது, அதன் மூலப்பொருளுக்குப் பதினெட்டு மாதம் தேவை. கடற்கரையில், மிமிசல், கட்டுமாவடியின் சுண்ணாம்புக்காரர் அல்லது களக்காரர் குடும்பங்கள் தேவஸ்தானத்திலும் தொண்டைமான் ஜமீனிலும் சிப்பிப் பட்டம் என்னும் வாரி எடுக்கும் உரிமையைப் பெற்றிருக்கின்றன; எடையால் அன்று, படியால் சுட்டு விற்கின்றன. உள்நாட்டில், அரந்தாங்கி கரிசல் முடிச்சுத் தோண்டுபவர்கள் வடகிழக்குப் பருவமழைக்குப் பின் பருவகால உரிமையாகச் சுக்கான் கல் குழிக் குவாரிகளை உழைக்கிறார்கள்; வெள்ளாற்றுக் கரைச் செங்கல் களப் பிரிப்பாளர்கள் குறைவாகச் சுடப்பட்ட தள்ளுபடிகளைச் சுர்க்கியாக விற்கிறார்கள் — பஸ்ஸோலானிய சாளரம் குறுகியது என்பதால் மட்டுமே இருக்கும் தொழில் இது. இவர்கள் இருவருக்கும் மேலே, பெரிய ஸ்தபதியின் கீழ் கம்மாளர், விஸ்வகர்மா கல் தச்சர், சுதைச் சிற்பி பரம்பரைகள்; பத்து முதல் பன்னிரண்டு ஆண்டு பழகுதல், ஆயுத பூஜையில் கரண்டியும் தூக்குக் குண்டும் வழிபாடு. இவர்களைக் கட்டும் கடிகாரம் பன்னிரண்டாண்டு அஷ்டபந்தன மகா கும்பாபிஷேகம்: பதினொரு ஆண்டு தொழில் பட்டினி கிடக்கிறது, பன்னிரண்டாம் ஆண்டு மூழ்கிப் போகிறது. சுதைக் காரை பக்குவ குழியில் பன்னிரண்டு முதல் பதினெட்டு மாதம் முதிர வேண்டும் என்பதால், பணி தொடங்குவதற்கு ஒன்றரை ஆண்டு முன்பே குழித் தொடரை நிரப்ப வேண்டும்; எனவே திட்டமிட வேண்டிய தரப்பு ஸ்தபதி அல்ல, நாட்காட்டியையும் தானியத்தையும் வைத்திருக்கும் தேவஸ்தானமே. அந்த ஒற்றைக் கட்டமைப்பு உண்மையே அதைச் சுற்றி வளர்ந்த நிறுவனங்களை விளக்குகிறது: வேலைக்கு வேலை வாங்குவதற்குப் பதில் நிலையான குழிக் குத்தகைகள்; சுண்ணாம்பைக் கட்டியாக அன்று காரையாகக் கோயில் கணக்கில் சுட்டுச் சேமிப்பது; பணிகளுக்கு இடையில் நெல்லில் ஸ்தபதி குடும்பங்களைத் தக்கவைப்பது; கடந்த பூச்சுக்குப் பணம் திருப்பாமல் வருங்காலப் பூச்சுக்கு நிதி தரும் கல்வெட்டுத் திருப்பணி நிவந்தங்கள். சிமெண்ட் வந்ததும் இந்த அமைப்பு உடைந்தது, ஏனெனில் சிமெண்டுக்குப் பதினெட்டு மாதமும் தேவையில்லை, நிலையான குத்தகையும் தேவையில்லை; முழுச் சங்கிலியின் பொருளாதாரக் காரணமே கரைந்தது. இன்று அது மறுமுனையிலிருந்து மீண்டும் கூட்டப்படுகிறது — முதிர்ந்த காரையையும் பசை நீரையும் கட்டாயமாக்கும் பழமைப் பாதுகாப்பு ஒப்பந்தங்கள், ஒரு சதுர மீட்டர் சுதையை வாங்குவதற்கு முன்பே குழித் தொடரையும் நொதிப்பு ஜாடிகளையும் காத்திருப்பையும் மீண்டும் உருவாக்கியே ஆக வேண்டும்.",
        "sources": [
            "Devasthanam and Tondaiman Zamindari Records of Chippi-Pattam Shell-Dredging Leases, Mimisal and Kattumavadi",
            "Oral Testimony of Avudaiyarkoil Periya Sthapathi Households and Aranthangi Nodule-Digger Families",
            "Kumbabishekam Campaign Accounts and Thirupani Endowment Inscriptions of the Pudukkottai Tract"
        ],
        "content": """
# Avudaiyarkoil Traditional Sudhai Stapathis Guilds and Hereditary Chunnam Lime Burners

The Avudaiyarkoil stucco trade was **never one workshop**. It was **four separate standings joined by a calendar** — and its defining problem is that **its clock runs at twelve years while its raw material needs eighteen months**.

## 1. Four Standings

- **At the strand** — the **chunnambukkaarar** or **kalam-kaarar** lime-burner households of **Mimisal** and **Kattumavadi**, holding **chippi-pattam** shell-dredging rights from the **devasthanam** and the **Tondaiman zamindari**, burning and selling **by the padi and not by weight**.
- **Inland** — the **Aranthangi karisal** nodule-diggers, working the **sukkan-kal** pit-quarries as a **seasonal right after the north-east monsoon**.
- **On the river** — the **Vellar-bank chengal brick-field sorters**, selling **underburnt rejects as surki**: a trade that exists **only because the pozzolanic window is narrow**.
- **Above all three** — the **Kammalar** and **Vishvakarma kal-thachar** and **sudhai-sirpi** lineages under a **periya sthapathi**, with **ten to twelve years of apprenticeship**, and trowel and plumb bob worshipped at **Ayudha Puja**.

## 2. The Clock

The binding instrument is the **twelve-year ashtabandhana maha-kumbabishekam**. The trade **starves for eleven years and is overwhelmed in the twelfth**.

And because sudhai putty must mature **twelve to eighteen months** in the **pakkuva-kuzhi**, the **pit line has to be charged a year and a half before the campaign opens**. So the party that must plan is **not the sthapathi but the devasthanam** — the one that holds the calendar and the grain.

## 3. What That One Fact Built

Every institution here follows from it:

- **standing pit leases** rather than job-by-job purchase;
- lime burnt **on temple account and stored as putty, not as quicklime**;
- **sthapathi households retained on paddy between campaigns**;
- inscriptional **thirupani endowments that fund a future recoating** rather than reimburse a past one.

## 4. Break and Reassembly

The establishment **broke when cement arrived** — not because cement was better, but because **cement needs no eighteen months and no standing lease**, and so **dissolved the economic reason for the whole chain**. The burners, the diggers, the sorters and the waiting all lost their function at once.

It is being **reassembled now from the other end**: conservation contracts that **specify aged putty and pasaineer** must **recreate the pit line, the ferment jars and the waiting** before they can buy a single square metre of sudhai. The craft is returning as a **procurement requirement** before it returns as a trade.
"""
    },
    {
        "slug": "place-avudaiyarkoil-ancient-pandya-chunnam-haven",
        "file": "place-avudaiyarkoil-ancient-pandya-chunnam-haven.md",
        "category": "place",
        "name_en": "Avudaiyarkoil: Ancient Southern Pandya Marine Shell Lime, Surki & Sudhai Craft Haven",
        "name_ta": "ஆவுடையார்கோவில் - பண்டைய தென் பாண்டிய சிப்பிச் சுண்ணம், சுர்க்கி மற்றும் சுதைக்கலைத் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The lime and stucco town of the southern Pandya country, at lat 10.0800 lng 79.0300 in Aranthangi taluk of Pudukkottai district, in the Marutham wet-paddy register, set about twelve kilometres back from the Palk Bay strand on the lower Vellar and Pambar drainage, between the dredging villages of Mimisal and Kattumavadi on the coast and the karisal black-cotton tracts of Aranthangi inland. Its temple is the Atmanathaswamy or Athmanathar shrine of Thirupperunthurai, the sanctum that famously holds no murti at all but only the avudaiyar pedestal, the formless worship from which the town takes its name, celebrated as the place of Manickavasagar and the Thiruvasagam and known architecturally for razor-thin stone chain and lattice work and for stone-ribbed mandapa ceilings cut to imitate timber. The lime haven is not built on that fame but on a geological hinge, and three conditions coincide here as nowhere else in the southern Pandya country: sub-fossil matti clam and aatru-chippi shell banks and raised chippi-medu mounds at the Vellar mouth running ninety-seven to ninety-nine percent calcium carbonate, which burn to a white fat non-hydraulic lime fit for a sudhai skin; botryoidal sukkan-kal calcrete nodules in the Aranthangi karisal running eight to eighteen percent silica and alumina, which burn to a feebly hydraulic lime for foundations and tank faces; and chengal brick-fields on the Vellar bank whose underburnt rejects grind to surki pozzolan. Because a lagoon district has shell and no calcrete, an inland tract has calcrete and no shell, and a brick town has neither, Avudaiyarkoil is the one place where a mason could specify a mortar by use rather than accept his district's single product, and the kalappu blending rules, the three-pit mulgu-vadi-pakkuva slaking line, the moonru-kan chunnak-kalam continuous kilns, the six-and-a-half-metre karai-chekku troughs with their tandem urundai-kal rollers and the four-coat sudhai of the sthapathi households all follow from that one advantage. Its economic clock was the twelve-year ashtabandhana kumbabishekam of the Atmanathaswamy and the surrounding Pudukkottai-Aranthangi temples, which is a quite different thing from the lagoon lime ports of Muthupet and Marakkanam downcoast: those were feedstock towns that shipped chunnam out in bags, while Avudaiyarkoil was a finishing town that consumed its own lime on its own gopurams.",
        "summary_ta": "தென் பாண்டிய நாட்டின் சுண்ணாம்பு, சுதை ஊர் — அட்சரேகை 10.0800, தீர்க்கரேகை 79.0300; புதுக்கோட்டை மாவட்டம், அரந்தாங்கி வட்டம்; மருதத் திணை நஞ்சை நிலம்; பாக்கு வளைகுடாக் கரையிலிருந்து ஏறத்தாழ பன்னிரண்டு கிலோமீட்டர் உள்ளே, கீழ் வெள்ளாறு மற்றும் பாம்பாறு வடிநிலத்தில், கடற்கரையின் மிமிசல், கட்டுமாவடி வாரி எடுக்கும் ஊர்களுக்கும் உள்நாட்டின் அரந்தாங்கி கரிசல் நிலங்களுக்கும் இடையே அமைந்துள்ளது. இதன் கோயில் திருப்பெருந்துறையின் ஆத்மநாதசுவாமி அல்லது ஆத்மநாதர் ஆலயம் — கருவறையில் எந்த மூர்த்தமும் இல்லாமல் ஆவுடையார் பீடம் மட்டுமே உள்ள, உருவமற்ற வழிபாட்டால் பெயர் பெற்ற தலம்; மாணிக்கவாசகரின், திருவாசகத்தின் தலமாகப் போற்றப்படுவது; கட்டிடக் கலையில் முடி நுண்மையான கல் சங்கிலி, கல் ஜாலி வேலைப்பாட்டுக்கும், மரம் போலக் குடைந்த கல் விட்டக் கூரை மண்டபங்களுக்கும் புகழ் பெற்றது. சுண்ணாம்புத் தளம் அந்தப் புகழின் மேல் கட்டப்பட்டதல்ல, ஒரு நிலவியல் முனையின் மேல் கட்டப்பட்டது; தென் பாண்டிய நாட்டில் வேறெங்கும் இல்லாதவாறு மூன்று காரணிகள் இங்கே ஒன்றுசேர்கின்றன: வெள்ளாற்று முகத்துவாரத்தில் தொண்ணூற்று ஏழு முதல் தொண்ணூற்று ஒன்பது விழுக்காடு கால்சியம் கார்பனேட் கொண்ட துணைப் படிம மட்டிச் சிப்பி, ஆற்றுச் சிப்பிப் படுகைகளும் உயர்ந்த சிப்பி மேடுகளும் — இவை சுதைத் தோலுக்கு ஏற்ற வெண்மையான, கொழுத்த, நீரியல் அல்லாத சுண்ணாம்பாகச் சுடுகின்றன; அரந்தாங்கி கரிசலில் எட்டு முதல் பதினெட்டு விழுக்காடு சிலிக்கா, அலுமினா கொண்ட குலைக் கொத்தான சுக்கான் கல் முடிச்சுகள் — அடித்தளத்துக்கும் ஏரி முகப்புக்கும் ஏற்ற மெல்லிய நீரியல் சுண்ணாம்பு; வெள்ளாற்றுக் கரைச் செங்கல் களங்கள், அவற்றின் குறைவாகச் சுடப்பட்ட தள்ளுபடிகள் சுர்க்கி பஸ்ஸோலானாக அரைபடுகின்றன. கழிமுக வட்டாரத்தில் சிப்பி உண்டு முடிச்சு இல்லை, உள்நாட்டில் முடிச்சு உண்டு சிப்பி இல்லை, செங்கல் ஊரில் இரண்டும் இல்லை என்பதால், தன் வட்டாரத்தின் ஒற்றைப் பொருளை ஏற்பதற்குப் பதில் பயன்பாட்டுக்கேற்ப ஒரு காரையை ஒரு கொத்தனார் குறிப்பிட முடிந்த ஒரே இடம் ஆவுடையார்கோவில்; கலப்பு விதிகள், முழுகு-வடி-பக்குவ என்ற மூன்று குழி ஆற்றும் தொடர், மூன்று கண் சுண்ணக் கள தொடர்ச் சூளைகள், அடுத்தடுத்த உருண்டைக் கற்களுடன் ஆறரை மீட்டர் காரைச் செக்குத் தொட்டிகள், ஸ்தபதி குடும்பங்களின் நான்கு அடுக்குச் சுதை — அனைத்தும் அந்த ஒரே சாதகத்திலிருந்தே வருகின்றன. இதன் பொருளாதாரக் கடிகாரம் ஆத்மநாதசுவாமி மற்றும் சுற்றியுள்ள புதுக்கோட்டை-அரந்தாங்கி கோயில்களின் பன்னிரண்டாண்டு அஷ்டபந்தன கும்பாபிஷேகம். கரையோரம் கீழே உள்ள முத்துப்பேட்டை, மரக்காணம் கழிமுகச் சுண்ணாம்புத் துறைகளிலிருந்து இது முற்றிலும் வேறு: அவை சுண்ணாம்பை மூட்டைகளில் ஏற்றி அனுப்பிய மூலப்பொருள் ஊர்கள், ஆவுடையார்கோவில் தன் சுண்ணாம்பைத் தன் கோபுரங்களிலேயே தீர்த்த முடிவுப் பணி ஊர்.",
        "sources": [
            "Pudukkottai District Gazetteer and Aranthangi Taluk Revenue and Village Records",
            "Atmanathaswamy Temple Thirupperunthurai Architectural and Kumbabishekam Documentation, Avudaiyarkoil",
            "Coastal Survey of the Lower Vellar and Pambar Mouths, Mimisal to Manamelkudi"
        ],
        "content": """
# Avudaiyarkoil: Ancient Southern Pandya Marine Shell Lime, Surki & Sudhai Craft Haven

The lime and stucco town of the southern Pandya country stands at **lat 10.0800, lng 79.0300**, in **Aranthangi taluk** of **Pudukkottai district**, in the **Marutham** wet-paddy register — about **twelve kilometres back from the Palk Bay strand**, on the **lower Vellar and Pambar** drainage, between the dredging villages of **Mimisal** and **Kattumavadi** on the coast and the **karisal** black-cotton tracts of **Aranthangi** inland.

## 1. The Temple of the Formless

Its temple is the **Atmanathaswamy** (**Athmanathar**) shrine of **Thirupperunthurai** — the sanctum that famously holds **no murti at all**, only the **avudaiyar pedestal**, the **formless worship** from which the town takes its name. It is celebrated as the place of **Manickavasagar** and the **Thiruvasagam**, and known architecturally for **razor-thin stone chain and lattice work** and for **stone-ribbed mandapa ceilings cut to imitate timber**.

## 2. But the Lime Haven Is Not Built on That Fame

It is built on a **geological hinge**. Three conditions coincide here as nowhere else in the southern Pandya country:

1. **Shell** — sub-fossil **matti** clam and **aatru-chippi** banks and raised **chippi-medu** mounds at the Vellar mouth, **97–99 % CaCO3**, burning to a **white, fat, non-hydraulic** lime fit for a **sudhai skin**.
2. **Calcrete** — botryoidal **sukkan-kal** nodules in the Aranthangi karisal, **8–18 % silica and alumina**, burning to a **feebly hydraulic** lime for foundations and tank faces.
3. **Surki** — **chengal** brick-fields on the Vellar bank, whose **underburnt rejects** grind to **pozzolan**.

A lagoon district has shell and no calcrete. An inland tract has calcrete and no shell. A brick town has neither. **Avudaiyarkoil is the one place where a mason could specify a mortar by use** rather than accept his district's single product.

## 3. What Follows From One Advantage

The **kalappu** blending rules; the three-pit **mulgu–vadi–pakkuva** slaking line; the **moonru-kan chunnak-kalam** continuous kilns; the **six-and-a-half-metre karai-chekku** troughs with their **tandem urundai-kal** rollers; and the **four-coat sudhai** of the sthapathi households — all of it follows from that single geographical accident.

## 4. A Finishing Town, Not a Feedstock Port

Its economic clock was the **twelve-year ashtabandhana kumbabishekam** of the Atmanathaswamy and the surrounding **Pudukkottai–Aranthangi** temples. That makes it a quite different kind of place from the lagoon lime ports of **Muthupet** and **Marakkanam** along the coast. Those were **feedstock towns that shipped chunnam out in bags**. Avudaiyarkoil was a **finishing town that consumed its own lime on its own gopurams** — which is why the craft here is remembered as sculpture and not as an industry.
"""
    },
    {
        "slug": "text-classical-tamil-manimekalai-and-silappadikaram-on-sudhai-stucco-statues",
        "file": "text-classical-tamil-manimekalai-and-silappadikaram-on-sudhai-stucco-statues.md",
        "category": "text",
        "name_en": "Classical Tamil Epics Manimekalai & Silappadikaram on Fine White Stucco Statuary and Citadels",
        "name_ta": "வெண்சுதைச் சிற்பங்கள் மற்றும் மாட மாளிகைகள் குறித்த மணிமேகலை மற்றும் சிலப்பதிகாரப் பதிவுகள்",
        "era": "Sangam to Post-Sangam Era",
        "year_start": -300,
        "year_end": 600,
        "thinai": "marutham",
        "summary_en": "The epic dossier read not for its devotion or its narrative but for four technical facts about lime that nothing else in pre-medieval Tamil country records, since no stucco of that age survives anywhere in the south and the poems are therefore the only witness. The first fact is colour and finish: Manimekalai and Silappadikaram do not say white, they say moonlit silver, and the comparison is to a reflecting surface, which is evidence for a burnished and compacted skin rather than a limewash, because a limewash is matt and cannot be likened to metal. The second is that the medium is figured and modelled: the epics place bhuta guardians, makara forms and crowded relief on gateways and on the towers of Puhar's Chakravalakottam, which means the trade already had a modelling practice and not merely a rendering practice, and that there existed craftsmen who built figures in the plaster rather than carving them from stone. The third is maintenance: the poems describe repainting, re-whitening and the festival dressing of the citadel at Indra Vizha, which implies a cycle and therefore an establishment paid to run it, and that is the earliest evidence for the sudhai-thirupani habit that later Chola and Pandya kalvettu record in grain and coin. The fourth is scale and placement: the ven-sudhai-maadam of Pattinappalai, the nilaa-mutram moonlit terraces of Nedunalvadai, and the multi-storeyed plastered mansions of Maduraikanchi and Perumpanarruppadai put the material on roofs, terraces and upper storeys, which is a load statement, since a heavy render cannot go there and a light brick-cored stucco can. Together these four make the epics the primary evidence that the polished, figured, maintained lime skin of Tamil country was a Sangam-era and not a medieval invention, and they leave exactly one thing unrecorded, the recipe, which is why the Avudaiyarkoil pit line and ferment jars have to be read backwards from surviving fabric and living practice rather than forwards from the texts.",
        "summary_ta": "இந்தக் காப்பியத் தொகுப்பு பக்திக்காகவோ கதைக்காகவோ அன்று, இடைக்காலத்துக்கு முந்தைய தமிழ் நாட்டில் வேறு எதுவும் பதிவு செய்யாத சுண்ணாம்பு பற்றிய நான்கு தொழில்நுட்ப உண்மைகளுக்காகப் படிக்கப்படுகிறது; அந்தக் காலத்து சுதை எதுவும் தென்னாட்டில் எங்கும் எஞ்சவில்லை என்பதால் இந்தப் பாடல்களே ஒரே சாட்சி. முதல் உண்மை நிறமும் முடிவும்: மணிமேகலையும் சிலப்பதிகாரமும் வெண்மை என்று சொல்லவில்லை, நிலவொளி வெள்ளி என்றே சொல்கின்றன; ஒப்பீடு ஒளி எதிரொளிக்கும் பரப்புக்கு — அது வெள்ளையடிப்பு அன்று, வழவழப்பாக்கப்பட்டு இறுக்கப்பட்ட தோல் என்பதற்கான சான்று, ஏனெனில் வெள்ளையடிப்பு மங்கலானது, உலோகத்துடன் ஒப்பிட இயலாது. இரண்டாம் உண்மை, ஊடகம் உருவம் அமைந்தது, வார்க்கப்பட்டது: காப்பியங்கள் பூத காவலர்களையும் மகர வடிவங்களையும் நெருக்கமான புடைப்புச் சிற்பங்களையும் வாயில்களிலும் பூம்புகாரின் சக்கரவாளக் கோட்டத் தூண்களிலும் நிறுத்துகின்றன; எனவே அத் தொழிலுக்கு வெறும் பூசும் முறை அன்று, வார்க்கும் முறையே ஏற்கெனவே இருந்தது, கல்லைச் செதுக்காமல் காரையிலேயே உருவங்களைக் கட்டிய கைவினைஞர்களும் இருந்தனர். மூன்றாம் உண்மை பராமரிப்பு: இந்திர விழாவில் நகரை மீண்டும் வண்ணம் தீட்டுவது, வெண்மையாக்குவது, அலங்கரிப்பது என்று பாடல்கள் விவரிக்கின்றன; அது ஒரு சுழற்சியைக் குறிக்கிறது, எனவே அதை நடத்தக் கூலி பெற்ற ஓர் அமைப்பையும் குறிக்கிறது — பின்னாளில் சோழ, பாண்டியக் கல்வெட்டுகள் நெல்லிலும் காசிலும் பதிவு செய்த சுதைத் திருப்பணிப் பழக்கத்துக்கான மிகப் பழைய சான்று இதுவே. நான்காம் உண்மை அளவும் இடமும்: பட்டினப்பாலையின் வெண்சுதை மாடம், நெடுநல்வாடையின் நிலா முற்றம், மதுரைக்காஞ்சியிலும் பெரும்பாணாற்றுப்படையிலும் வரும் பல தள சுண்ணம் பூசிய மாளிகைகள் — இவை அந்தப் பொருளைக் கூரைகளிலும் முற்றங்களிலும் மேல் தளங்களிலும் நிறுத்துகின்றன; அது ஒரு சுமைக் கூற்று, ஏனெனில் கனமான பூச்சு அங்கே ஏற முடியாது, செங்கல் உள்ளகம் கொண்ட இலகுவான சுதை ஏறும். இந்த நான்கும் சேர்ந்து, தமிழ் நாட்டின் வழவழப்பான, உருவம் அமைந்த, பராமரிக்கப்பட்ட சுண்ணாம்புத் தோல் இடைக்காலக் கண்டுபிடிப்பு அன்று, சங்ககாலத்ததே என்பதற்கான முதன்மைச் சான்றாக காப்பியங்களை நிறுத்துகின்றன. அவை ஒன்றை மட்டும் பதிவு செய்யாமல் விட்டுவிடுகின்றன — செய்முறையை; அதனால்தான் ஆவுடையார்கோவில் குழித் தொடரையும் நொதிப்பு ஜாடிகளையும் நூல்களிலிருந்து முன்னோக்கி அன்று, எஞ்சிய கட்டமைப்பிலிருந்தும் வாழும் வழக்கிலிருந்தும் பின்னோக்கியே படிக்க வேண்டியுள்ளது.",
        "sources": [
            "Manimekalai of Seethalai Sathanar, Cantos on Puhar's Chakravalakottam and the White Viharas",
            "Silappadikaram of Ilango Adigal, Indra Vizha and Citadel Descriptions with Classical Commentaries",
            "Pattinappalai, Nedunalvadai, Maduraikanchi and Perumpanarruppadai Passages on Ven-Sudhai Maadam"
        ],
        "content": """
# Classical Tamil Epics Manimekalai & Silappadikaram on Fine White Stucco Statuary and Citadels

Read here **not for devotion and not for narrative**, but for **four technical facts about lime** that nothing else in pre-medieval Tamil country records. **No stucco of that age survives anywhere in the south.** The poems are the only witness we have.

## 1. Colour and Finish

**Manimekalai** and **Silappadikaram** do not say *white*. They say **moonlit silver** — and the comparison is to a **reflecting surface**. That is evidence for a **burnished and compacted skin**, not a limewash: a limewash is **matt**, and cannot be likened to metal. The polished **palingu** finish is therefore attested, by inference, a thousand years before any surviving example of it.

## 2. Figured, Not Merely Rendered

The epics place **bhuta guardians**, **makara** forms and **crowded relief** on gateways and on the towers of Puhar's **Chakravalakottam**. The trade therefore already had a **modelling practice** and not merely a rendering practice — there were craftsmen who **built figures in the plaster** rather than carving them from stone.

## 3. Maintenance

The poems describe **repainting, re-whitening and the festival dressing of the citadel at Indra Vizha**. That implies a **cycle**, and a cycle implies **an establishment paid to run it**. This is the earliest evidence for the **sudhai-thirupani** habit that later **Chola and Pandya kalvettu** record in grain and coin.

## 4. Scale and Placement

The **ven-sudhai-maadam** of **Pattinappalai**, the **nilaa-mutram** moonlit terraces of **Nedunalvadai**, and the multi-storeyed plastered mansions of **Maduraikanchi** and **Perumpanarruppadai** put the material on **roofs, terraces and upper storeys**.

That is a **load statement**. A heavy render cannot go there; a **light brick-cored stucco can**. The placement in the poetry is quiet structural evidence for the hollow, cored, armature-carried figure.

## 5. What They Do Not Say

Together these four make the epics the **primary evidence** that the polished, figured, maintained lime skin of Tamil country was a **Sangam-era and not a medieval invention**.

And they leave **exactly one thing unrecorded: the recipe.** No poem gives a ratio, a firing temperature or a ferment. That is why the **Avudaiyarkoil pit line and ferment jars** have to be read **backwards from surviving fabric and living practice**, rather than forwards from the texts.
"""
    }
]


EDGES = [
    [
        "technology-seashell-and-kankar-calcination-pit-slaking-and-jaggery-fermentation",
        "produces",
        "artifact-fermented-lime-surki-bonding-mortars-and-fine-sculptural-sudhai-plasters",
        "material_culture",
        "Sangam Era to Modern Era",
        "The strained pakkuva-kuzhi putty and the fermented pasaineer are what the karai, the palingu-chunnam and the sudhai icons are all made from",
        "Avudaiyarkoil Pit-Line and Trough Practice Testimony"
    ],
    [
        "technology-seashell-and-kankar-calcination-pit-slaking-and-jaggery-fermentation",
        "applies_concept",
        "concept-carbonation-crystallization-kinetics-and-organic-mucilage-tensile-toughening",
        "material_culture",
        "Ancient to Modern Era",
        "Two firing temperatures, drowning rather than sprinkling and a forty-day ferment are the dead-burn threshold, the exotherm and the aldonic acid chemistry run as craft rules",
        "Thermogravimetric and Physical Chemistry Analysis"
    ],
    [
        "technology-rotary-bullock-mortar-grinding-and-fine-sudhai-stucco-sculpting",
        "uses_tool",
        "artifact-circular-granite-chekku-grinding-troughs-and-brass-carving-trowels",
        "material_culture",
        "Medieval Pandya Era to Modern Era",
        "Grinding takes the sixteen-segment karai-chekku and its tandem urundai-kal, and modelling takes the graded brass karandi set no iron may replace",
        "Vellar Basin Tool Inventory and Smithy Testimony"
    ],
    [
        "technology-rotary-bullock-mortar-grinding-and-fine-sudhai-stucco-sculpting",
        "produces",
        "artifact-fermented-lime-surki-bonding-mortars-and-fine-sculptural-sudhai-plasters",
        "material_culture",
        "Medieval Pandya Era to Modern Era",
        "The four-coat build closed with a burnished vennai-pootu is how the sudhai icon and the polished palingu-chunnam wall actually come into being",
        "Stratigraphic Section Study of Pudukkottai Tract Stucco"
    ],
    [
        "technology-rotary-bullock-mortar-grinding-and-fine-sudhai-stucco-sculpting",
        "applies_concept",
        "concept-carbonation-crystallization-kinetics-and-organic-mucilage-tensile-toughening",
        "material_culture",
        "Ancient to Modern Era",
        "The kai-pidi damp-grinding rule and the coat left deliberately to crack are shrinkage control and crack blunting executed as workshop discipline",
        "Fracture Mechanics Testing of Fibre-Modified Lime Pastes"
    ],
    [
        "concept-avudaiyarkoil-vellar-marine-estuarine-shell-banks-and-calcareous-terroir",
        "located_in",
        "place-avudaiyarkoil-ancient-pandya-chunnam-haven",
        "material_culture",
        "Ancient to Modern Era",
        "The Mimisal and Kattumavadi shell banks, the Aranthangi karisal nodule quarries and the Vellar-bank surki fields are all of this one hinge of country",
        "Geological Survey of the Lower Vellar and Pambar Mouths"
    ],
    [
        "institution-avudaiyarkoil-traditional-stucco-stapathis-and-lime-slaking-guilds",
        "located_in",
        "place-avudaiyarkoil-ancient-pandya-chunnam-haven",
        "material_culture",
        "Medieval Pandya Era to Modern Era",
        "The periya sthapathi households, the chippi-pattam burner families and the brick-field sorters are all based on this stretch of the lower Vellar",
        "Pudukkottai Gazetteer and Devasthanam Lease Records"
    ],
    [
        "institution-avudaiyarkoil-traditional-stucco-stapathis-and-lime-slaking-guilds",
        "uses_tool",
        "technology-seashell-and-kankar-calcination-pit-slaking-and-jaggery-fermentation",
        "material_culture",
        "Medieval Pandya Era to Modern Era",
        "Charging the pit line eighteen months before a kumbabishekam is a standing devasthanam obligation and not a sthapathi's purchase",
        "Kumbabishekam Campaign Accounts of the Pudukkottai Tract"
    ],
    [
        "text-classical-tamil-manimekalai-and-silappadikaram-on-sudhai-stucco-statues",
        "documents",
        "technology-rotary-bullock-mortar-grinding-and-fine-sudhai-stucco-sculpting",
        "material_culture",
        "Sangam to Post-Sangam Era",
        "Moonlit-silver surfaces and figured gateway bhutas are poets describing a burnished skin and a modelling practice, not a whitewash",
        "Literary Analysis"
    ],
    [
        "text-classical-tamil-manimekalai-and-silappadikaram-on-sudhai-stucco-statues",
        "documents",
        "concept-sangam-temple-sudhai-figurines-and-chola-pandya-architectural-canons",
        "material_culture",
        "Sangam to Medieval Pandya Era",
        "The Indra Vizha re-whitening of the citadel is the earliest witness to the renewal ethic that the thirupani grants later fund in grain and coin",
        "Comparative Literary and Epigraphic Analysis"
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
