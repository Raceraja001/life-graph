#!/usr/bin/env python3
"""
Harvester: Batch 80 Corpus 1 - Ancient Tamil Swamimalai Sacred Bell-Metal Bronze Cymbal
(Jalra / Thalam) High-Tin Lost-Wax Casting & Acoustic Tuning

The Markdown dossiers in moolam-chronicles/knowledge are canonical; this script reads them
(it does not rewrite them), upserts lore nodes, connects edges and embeds dual EN/TA RAG chunks.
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


LAT, LNG = 10.9500, 79.3300
LOCATION = "place-swamimalai-ancient-cholanadu-cymbal-haven"
BATCH = "batch80-corpus1"

ORAL = "Oral Testimony of Swamimalai and Kumbakonam Sthapathi Bell-Metal Casters and Cymbal Turners"
METALLURGY = "Archaeometallurgy of South Indian High-Tin Bronze (S. Srinivasan and I. Glover on wrought, quenched and cast high-tin bronzes of Kerala and Tamil Nadu)"
ACOUSTICS = "Musical Acoustics Literature on Cymbals, Plates and Bells (N. H. Fletcher and T. D. Rossing, The Physics of Musical Instruments)"
GI = "Geographical Indications Registry: Swamimalai Bronze Icons; Poompuhar and Tamil Nadu Handicrafts Literature"
SHILPA = "Shilpa Sastra and Agama Texts on Image Making and Panchaloha (Manasara, Mayamata, Shilparatna)"
TEVARAM = "Tevaram of Sambandar, Appar and Sundarar (Tirumurai 1-7) and the Periya Puranam of Sekkizhar"
SILAP = "Silappadikaram of Ilango Adigal, Arangetru Kaathai, with the commentary of Adiyarkunallar (U. V. Swaminatha Iyer edition)"
GAZETTEER = "Tanjore District Manual and Gazetteer (T. Venkasami Rao 1883; F. R. Hemingway 1906)"
SII = "South Indian Inscriptions Vol. II (Thanjavur Brihadisvara temple inscriptions of Rajaraja I)"

T_CAST = "technology-high-tin-bell-metal-alloying-and-lost-wax-disc-mold-casting"
T_TUNE = "technology-hammer-planishing-lathe-turning-and-frequency-tuning-of-cymbals"
A_THALAM = "artifact-swamimalai-resonant-bronze-thalam-cymbals-and-braided-silk-cords"
A_KIT = "artifact-charnockite-planishing-stakes-iron-turning-chisels-and-tuning-anvils"
C_SCI = "concept-beta-phase-high-tin-bronze-damping-mechanics-and-harmonic-overtones"
C_TERROIR = "concept-swamimalai-cauvery-fine-silt-clay-and-chola-temple-ritual-acoustics-terroir"
C_LORE = "concept-shilpa-sastra-panchaloha-canons-and-odhuvarmurthi-hymnal-meter-lore"
I_GUILD = "institution-swamimalai-traditional-sthapathi-bronze-casters-guilds-and-temple-mandis"
P_SMC = "place-swamimalai-ancient-cholanadu-cymbal-haven"
X_TXT = "text-tevaram-and-silappadikaram-aranketru-kaathai-on-thalam-rhythmic-cymbals"

# Existing nodes from earlier batches that this corpus links to.
P_ICON = "place-swamimalai-ancient-chola-panchaloha-icon-casting-haven"
I_ICON_GUILD = "institution-swamimalai-sthapathi-guild-of-hereditary-imperial-chola-bronze-casters"
C_7822 = "concept-seventy-eight-twenty-two-high-tin-bell-bronze-metallurgy"
C_VANDAL = "concept-kaveri-riverbed-vandall-clay-plasticity-and-thermal-shock-resistance"
X_ARANG = "text-silappadikaram-arangetru-kadhai-dance-canon"

DOSSIERS = [
    {
        "slug": T_CAST,
        "category": "technology",
        "name_en": "High-Tin Bell-Metal Alloying & Lost-Wax Disc Mold Casting (Swamimalai Thalam Cymbals)",
        "name_ta": "சுவாமிமலை தாளம்: 78:22 செம்பு-ஈய வெண்கலக் கலவை, மெழுகுத் தட்டு அச்சு வார்ப்பு மற்றும் நீரில் அமிழ்த்திக் குளிர்வித்தல்",
        "era": "Chola Era to Modern Era",
        "year_start": 900,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Casting Swamimalai thalam and jalra cymbals in vengalam bell metal: weighing 78 parts copper to 22 parts tin (780 g copper, 220 g tin per kilogram, with 1-2% extra tin for oxidation losses), testing scrap by its silvery-grey fracture, melting copper at 1085 °C in a clay-graphite moosai crucible under charcoal and adding tin last, pouring at about 1000-1050 °C; pressing a 3-5 mm beeswax and kungiliyam resin wax disc with a raised boss and cord-hole pin; investing it in three coats of fine Cauvery vandal silt, sanded clay and husk clay; dewaxing, firing the mold red-hot and pouring; then reheating the brittle alpha-delta casting to dull cherry red (650-700 °C) in the beta field and quenching it edge-first in a water trough to beta-prime martensite so it can be hammered and turned.",
        "summary_ta": "சுவாமிமலை தாளம், ஜால்ரா வார்ப்பு: 78 பங்கு செம்பு 22 பங்கு வெள்ளீயம் கொண்ட வெண்கலம்; மூசையில் கரியின் கீழ் செம்பை உருக்கி ஈயத்தைக் கடைசியில் சேர்த்தல்; தேன் மெழுகும் குங்கிலியமும் கலந்த மெழுகுத் தட்டில் குமிழும் கயிற்றுத் துளையும்; காவிரி வண்டல் மண், மணல் கலந்த களிமண், உமி கலந்த களிமண் என மூன்று அடுக்கு அச்சு; மெழுகை உருக்கி வெளியேற்றி அச்சைச் சிவக்கச் சுட்டு உலோகம் ஊற்றுதல்; உடையும் தன்மை கொண்ட வார்ப்பை மங்கிய செந்நிறம் வரை சூடாக்கி நீர்த் தொட்டியில் விளிம்பு முதலாக அமிழ்த்தி பீட்டா நிலையில் உறையவைத்தல்.",
        "sources": [ORAL, METALLURGY, GI],
    },
    {
        "slug": T_TUNE,
        "category": "technology",
        "name_en": "Hammer Planishing, Lathe Turning & Frequency Tuning of Cymbals (Swamimalai Thalam)",
        "name_ta": "சுவாமிமலை தாளம்: சுத்தியால் தட்டிச் சமன்செய்தல், கடைசல் இயந்திரத்தில் கடைதல் மற்றும் விளிம்பைக் கடைந்து சுருதி சேர்த்தல்",
        "era": "Chola Era to Modern Era",
        "year_start": 900,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Giving a quenched bell-metal cymbal its voice: crack-testing by tapping; cold hammer planishing over polished stone stakes with overlapping concentric blows from boss to rim to true, dome and work-harden the brim; centering the disc on a lac chuck of a bow lathe (kadaisal) or electric lathe by its boss and cord hole; turning off the black scale with hooked chisels to reveal golden metal, thinning the brim to 1.5-3 mm and leaving tone grooves; and rim-turning acoustic pitch tuning in pairs by ear, thinning the rim to lower the pitch and trimming the outside diameter or doming to raise it, leaving the pair a few hertz apart so it beats and 'breathes', and matching a pair to an Odhuvar's or nattuvanar's sruti.",
        "summary_ta": "வெண்கலத் தாளத்துக்குக் குரல் கொடுத்தல்: தட்டிப் பார்த்து விரிசல் அறிதல்; மெருகிட்ட கல் பட்டடை மேல் குமிழிலிருந்து விளிம்பு வரை வட்டமாகச் சுத்தியால் தட்டிச் சமன்செய்து வளைவு கொடுத்தல்; வில் கடைசலில் அரக்கு ஒட்டி மையப்படுத்துதல்; கொக்கி உளியால் கரும் படலம் நீக்கிப் பொன்னிற உலோகம் காட்டி விளிம்பை மெலிதாக்குதல்; இணைத் தாளங்களைக் காதால் கேட்டு, விளிம்பைக் கடைந்து சுருதியைக் குறைத்தல், விட்டத்தைக் குறைத்து உயர்த்துதல்; ஓதுவார் அல்லது நட்டுவனாரின் சுருதிக்கு ஏற்ப இணை சேர்த்தல்.",
        "sources": [ORAL, ACOUSTICS, METALLURGY],
    },
    {
        "slug": A_THALAM,
        "category": "artifact",
        "name_en": "Swamimalai Resonant Bronze Thalam Cymbals & Braided Silk Cords",
        "name_ta": "சுவாமிமலை ஒலிக்கும் வெண்கலத் தாளங்கள் மற்றும் பின்னிய பட்டுக் கயிறுகள்",
        "era": "Chola Era to Modern Era",
        "year_start": 900,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The finished matched pair: forms of the small thick-cupped kaithalam (5-8 cm) of Odhuvars and temple ritual, the heavy nattuvanga thalam of the Bharatanatyam dance master, the large flat jalra (10-20 cm) of bhajan groups and the pooja thalam; anatomy of boss (kumizh), brim, rim, cord hole and golden lathe-turned surface; the open 'ching' and damped 'chak' strokes that mark the tala cycle; braided red, yellow or maroon silk cords (pattu kayiru) threaded through the boss, knotted inside the cup and linking the pair; care, cracking, handing down from teacher to student, and how buyers judge a pair by the length of its ring.",
        "summary_ta": "நிறைவுற்ற இணைத் தாளங்கள்: ஓதுவார்களின் சிறிய ஆழ்குமிழ் கைத்தாளம், நட்டுவனாரின் கனமான நட்டுவாங்கத் தாளம், பஜனைக் குழுக்களின் பெரிய தட்டையான ஜால்ரா, பூஜைத் தாளம்; குமிழ், விளிம்பு, கயிற்றுத் துளை, கடைந்த பொன்னிற மேற்பரப்பு; தாளச் சுழற்சியைக் குறிக்கும் திறந்த 'சிங்' மற்றும் அடக்கிய 'சக்' அடிகள்; குமிழ்த் துளை வழியே கோர்த்து உள்ளே முடிச்சிட்ட சிவப்பு, மஞ்சள் பின்னிய பட்டுக் கயிறு.",
        "sources": [ORAL, TEVARAM, GI],
    },
    {
        "slug": A_KIT,
        "category": "artifact",
        "name_en": "Charnockite Planishing Stakes, Iron Turning Chisels & Tuning Anvils (Swamimalai Cymbal Workshop)",
        "name_ta": "சுவாமிமலைத் தாளப் பட்டறை: சார்னகைட் கல் பட்டடைகள், இரும்புக் கடைசல் உளிகள் மற்றும் சுருதி அடைகற்கள்",
        "era": "Chola Era to Modern Era",
        "year_start": 900,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The cymbal finisher's kit: domed, flat and cupped stakes of dense dark charnockite (blue granite) brought from Tiruchirappalli, Salem or Pudukkottai quarries because the delta has no rock, bedded in the floor and polished by generations of use; 150-400 g polished planishing hammers on tamarind hafts; the bow lathe (kadaisal) with a lac (arakku) chuck that holds a thin disc without distortion; hand-forged high-carbon iron hooked scrapers, round-nosed tools, parting tools and reamers (kadaisal uli); a horn anvil and iron striking rod for testing single cymbals; dividers (kavaraiyam) to match pairs; a reference pair and a sruti box; shared foundry tools.",
        "summary_ta": "தாளம் முடிப்பவரின் கருவிகள்: திருச்சி, சேலம், புதுக்கோட்டைக் குவாரிகளிலிருந்து கொண்டுவந்த அடர்ந்த கருநிற சார்னகைட் கல் பட்டடைகள் (குவிந்த, தட்டை, குழிந்த); புளிய மரக் கைப்பிடி கொண்ட மெருகிட்ட சிறு சுத்திகள்; அரக்கு ஒட்டும் வில் கடைசல்; கைவினைக் கொல்லர் அடித்த இரும்புக் கொக்கி உளி, உருண்டை உளி, பிரிப்பு உளி; தனித் தாளத்தைத் தட்டிப் பார்க்கும் அடைகல், இரும்புக் கம்பி; இணையைப் பொருத்தும் கவராயம்.",
        "sources": [ORAL, GI],
    },
    {
        "slug": C_SCI,
        "category": "concept",
        "name_en": "Beta-Phase High-Tin Bronze: Damping Mechanics & Harmonic Overtones of Cymbals",
        "name_ta": "பீட்டா நிலை உயர் ஈய வெண்கலம்: தாளங்களின் அதிர்வு அடங்கும் இயக்கவியல் மற்றும் மேல்சுர ஒலிகள்",
        "era": "Chola Era to Modern Era",
        "year_start": 900,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The science of a ringing cymbal: copper-tin phases (alpha, beta stable above about 586 °C, brittle delta Cu41Sn11 formed at the 520 °C eutectoid on slow cooling, and beta-prime martensite frozen in by quenching); why quenched 78:22 bell metal has low internal friction, high Q and a long ring while brass sounds dull; plate modes with nodal diameters and nodal circles, frequency proportional to thickness over radius squared; inharmonic, crowded overtones and the strike tone; how doming, the boss and hammer dents split degenerate modes into shimmer; strongest partials in the 1.5-6 kHz range where the ear is most sensitive; beating between a slightly detuned pair; open versus damped strokes.",
        "summary_ta": "ஒலிக்கும் தாளத்தின் அறிவியல்: செம்பு-வெள்ளீயக் கலவையின் ஆல்பா, பீட்டா, உடையும் டெல்டா நிலைகள், நீரில் அமிழ்த்துவதால் உறையும் பீட்டா மார்டென்சைட்; குறைந்த உள் உராய்வால் நீண்ட ஒலி; தகட்டின் அதிர்வு முறைகள், கணு விட்டங்கள், கணு வட்டங்கள்; தடிமன் கூடினால் சுருதி உயரும், ஆரம் கூடினால் குறையும்; முழு எண் மடங்கல்லாத மேல்சுரங்கள்; சுத்தி அடிகளால் மின்னும் ஒலி; சற்று வேறுபட்ட இணையின் துடிப்பு.",
        "sources": [METALLURGY, ACOUSTICS],
    },
    {
        "slug": C_TERROIR,
        "category": "concept",
        "name_en": "Swamimalai Cauvery Fine Silt Clay & Chola Temple Ritual Acoustics Terroir",
        "name_ta": "சுவாமிமலை காவிரி வண்டல் மண் மற்றும் சோழர் கோயில் வழிபாட்டு ஒலியியல் நிலப்பண்பு",
        "era": "Chola Era to Modern Era",
        "year_start": 900,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Terroir of the Swamimalai cymbal: fine vandal mann alluvial silt-clay dug from the Cauvery bed after floods recede, mostly finer than 50 microns, illite-kaolinite plastic yet silt-rich so it shrinks little, refractory and porous with husk, resisting thermal shock of a red-hot mold, and central to the Swamimalai Bronze Icons GI; scarcer since sand mining and lower flows; and the ritual sound space of Chola stone mandapams at Swamimalai, Darasuram, Kumbakonam and Thanjavur, whose long diffuse reverberation blurs drums while the sharp attack of a bell-metal thalam stays clear during deeparadhana, Tevaram singing, processions, Thai Poosam and the Mahamaham.",
        "summary_ta": "சுவாமிமலைத் தாளத்தின் நிலப்பண்பு: வெள்ளம் வடிந்த பின் காவிரிப் படுகையில் எடுக்கும் நுண்ணிய வண்டல் மண், சுருங்காத, வெப்பம் தாங்கும், அச்சுக்கு ஏற்ற களிமண்; மணல் அள்ளுதலால் அரிதாதல்; சுவாமிமலை, தாராசுரம், கும்பகோணம், தஞ்சாவூர் சோழர் கோயில்களின் கல் மண்டபங்களில் நீண்ட எதிரொலியில் மேளம் மங்கினாலும் வெண்கலத் தாளத்தின் கூர்மையான ஒலி தீபாராதனை, தேவாரம், ஊர்வலம், மகாமகம் ஆகியவற்றில் தெளிவாகக் கேட்பது.",
        "sources": [ORAL, GI, ACOUSTICS, GAZETTEER],
    },
    {
        "slug": C_LORE,
        "category": "concept",
        "name_en": "Shilpa Sastra Panchaloha Canons & Odhuvarmurthi Hymnal Meter Lore",
        "name_ta": "சிற்ப சாஸ்திர ஐம்பொன் நெறிகள் மற்றும் ஓதுவார்மூர்த்திகளின் பண்ணிசை யாப்பு மரபு",
        "era": "Pallava Era to Modern Era",
        "year_start": 600,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Two traditions that meet in the Swamimalai thalam: the Shilpa Sastra and Agama canon of panchaloha (aimpon) five-metal alloy for icons, its varying lists and token gold and silver, and why cymbals are instead cast in high-tin vengalam bell metal; tala as both iconometric face-length unit and musical cycle; and the Odhuvar (Odhuvarmurthi) temple singers of Tevaram, the forty-eight Tiruppadiyam singers of Rajaraja I's Thanjavur inscription, Dharmapuram and Thiruvavaduthurai Adheenam Tevaram schools, the panns (Natta-padai, Takkaragam, Kolli, Kausikam, Indalam, Sevvazhi, Panchamam, Yazhmuri, Sadari), viruttam metre of seer and asai mapped onto adi, rupaka and chapu tala, open and damped cymbal strokes, and the golden cymbals of Thirukolakka.",
        "summary_ta": "சுவாமிமலைத் தாளத்தில் சந்திக்கும் இரு மரபுகள்: திருமேனிகளுக்கான சிற்ப சாஸ்திர, ஆகம ஐம்பொன் நெறி, தாளங்கள் ஏன் உயர் ஈய வெண்கலத்தில் வார்க்கப்படுகின்றன; தாளம் என்பது சிற்ப அளவும் இசைச் சுழற்சியும்; தேவாரம் பாடும் ஓதுவார்மூர்த்திகள், இராஜராஜனின் திருப்பதியம் பாடும் நாற்பத்தெட்டுப் பேர், தருமபுரம் திருவாவடுதுறை ஆதீனத் தேவாரப் பாடசாலைகள், பண்கள், சீர் அசை யாப்பு, ஆதி ரூபக சாபு தாளங்கள், திருக்கோலக்காப் பொற்றாளம்.",
        "sources": [SHILPA, TEVARAM, SII, ORAL],
    },
    {
        "slug": I_GUILD,
        "category": "institution",
        "name_en": "Swamimalai Traditional Sthapathi Bronze Casters' Guilds & Temple Mandis",
        "name_ta": "சுவாமிமலை மரபுவழி ஸ்தபதி வெண்கல வார்ப்பாளர் சங்கங்கள் மற்றும் கோயில் சந்தைகள்",
        "era": "Chola Era to Modern Era",
        "year_start": 900,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "How Swamimalai's cymbal trade is organised: hereditary Vishwakarma (Kammalar, Achari) sthapathi households and their home pattarai workshops, the Chola-origin tradition, family apprenticeship and the Mamallapuram Government College of Architecture and Sculpture; cymbals as a side line beside icons, with rough castings bought from Nachiarkoil and Kumbakonam foundries; Vishwakarma sangams, craft cooperatives, Poompuhar and the Swamimalai Bronze Icons GI; temple and Adheenam orders and engraved donor pairs; Kumbakonam vessel bazaars, Mahamaham and Masi Magam festival stalls, Mylapore music dealers, online sales; and pressures of copper and tin prices, cheap sand-cast imports, clay scarcity and succession.",
        "summary_ta": "சுவாமிமலைத் தாள வணிகம்: மரபுவழி விஸ்வகர்மா ஸ்தபதி குடும்பங்களின் வீட்டுப் பட்டறைகள், குடும்பப் பயிற்சி, மாமல்லபுரம் சிற்பக் கல்லூரி; திருமேனிகளுடன் துணைத் தொழிலாகத் தாளம்; விஸ்வகர்மா சங்கங்கள், கூட்டுறவுச் சங்கங்கள், பூம்புகார், புவிசார் குறியீடு; கோயில், ஆதீன ஆணைகள்; கும்பகோணம் பாத்திரக் கடைகள், மகாமகம் திருவிழாக் கடைகள், மயிலாப்பூர் இசைக்கருவிக் கடைகள்; உலோக விலை, மலிவான இறக்குமதி, மண் பற்றாக்குறை.",
        "sources": [ORAL, GI, GAZETTEER],
    },
    {
        "slug": P_SMC,
        "category": "place",
        "name_en": "Swamimalai: Ancient Cholanadu Cymbal Haven",
        "name_ta": "சுவாமிமலை: பண்டைய சோழநாட்டுத் தாள வார்ப்பு உறைவிடம்",
        "era": "Chola Era to Modern Era",
        "year_start": 900,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Swamimalai at lat 10.9500 lng 79.3300, a Marutham temple town on the Cauvery alluvial plain in Kumbakonam taluk, Thanjavur district, 5-8 km west of Kumbakonam, near Darasuram, Thirubuvanam, Thiruvalanjuli, Pattiswaram and Nachiarkoil; seat of the Swaminathaswamy temple, one of Murugan's Arupadai Veedu where Swaminatha taught the meaning of Om to Shiva, on a built hill of sixty steps named for the Tamil years and praised in Arunagirinathar's Tiruppugazh; home of sthapathi bronze workshops that also cast and tune bell-metal thalam cymbals, bells and lamps; Chola, Nayak and Maratha patronage and the Bharatanatyam revival.",
        "summary_ta": "சுவாமிமலை (அட்சரேகை 10.9500, தீர்க்கரேகை 79.3300): தஞ்சாவூர் மாவட்டம் கும்பகோணம் வட்டத்தில் காவிரி வண்டல் சமவெளியில் உள்ள மருத நிலக் கோயில் நகரம்; முருகனின் ஆறுபடை வீடுகளில் ஒன்றான சுவாமிநாதசுவாமி கோயில், அறுபது தமிழ் ஆண்டுப் படிகள், அருணகிரிநாதரின் திருப்புகழ்; திருமேனிகளுடன் வெண்கலத் தாளங்கள், மணிகள், விளக்குகள் வார்க்கும் ஸ்தபதி பட்டறைகள்.",
        "sources": [GAZETTEER, ORAL, GI],
    },
    {
        "slug": X_TXT,
        "category": "text",
        "name_en": "Tevaram & the Silappadikaram Arangetru Kaathai on Thalam: Rhythmic Cymbals",
        "name_ta": "தேவாரமும் சிலப்பதிகார அரங்கேற்று காதையும் கூறும் தாளம்: இசைக்கும் கைத்தாளங்கள்",
        "era": "Sangam-Post Sangam Era to Chola Era",
        "year_start": 450,
        "year_end": 1150,
        "thinai": "Marutham",
        "summary_en": "Source survey of thalam in Tamil texts: the Silappadikaram Arangetru (Aranketru) Kaathai on Madhavi's debut before the Chola king at Puhar, the dance master, isaiyon, poet, thannumai drummer, flautist and yazh player, the rhythm terms paani, thookku and seer explained by Adiyarkunallar, and whether cymbals are meant; the Tevaram of Sambandar, Appar and Sundarar naming thalam among the instruments of Shiva's dance and devotees beating time; the Periya Puranam story of Sambandar's golden cymbals (pon thalam) at Thirukolakka with Thalapureeswarar and Osai Kodutha Nayaki; Rajaraja I's Tiruppadiyam singers; and what the texts do not say about Swamimalai, the alloy or tuning.",
        "summary_ta": "தமிழ் நூல்களில் தாளம் குறித்த ஆவண ஆய்வு: சிலப்பதிகார அரங்கேற்று காதையில் புகாரில் மாதவியின் அரங்கேற்றம், ஆடல் ஆசிரியன், இசையோன், தண்ணுமை ஆசிரியன், குழலோன், யாழாசிரியன், பாணி தூக்கு சீர் என்னும் தாளச் சொற்கள், அடியார்க்குநல்லார் உரை; தேவாரத்தில் சிவனின் ஆடலில் தாளம்; பெரியபுராணத்தில் திருக்கோலக்காவில் சம்பந்தருக்குப் பொற்றாளம், தாளபுரீஸ்வரர், ஓசை கொடுத்த நாயகி; இராஜராஜனின் திருப்பதியம் பாடுவோர்.",
        "sources": [SILAP, TEVARAM, SII, "Periya Puranam of Sekkizhar"],
    },
]

EDGES = [
    [T_CAST, "precedes", T_TUNE, "Quenched bell-metal castings go to the stake and lathe for planishing and tuning"],
    [T_CAST, "uses", C_TERROIR, "The investment mold's face coat is fine Cauvery vandal silt"],
    [T_TUNE, "produces", A_THALAM, "Planishing, turning and rim tuning give the matched pair its voice"],
    [T_TUNE, "uses", A_KIT, "Charnockite stakes, hammers, the lac-chuck lathe, chisels and tuning anvils"],
    [C_SCI, "explains", T_CAST, "The beta-phase quench avoids the brittle alpha-delta structure of slow cooling"],
    [C_SCI, "explains", T_TUNE, "Plate mode physics explains why thinning the rim lowers and trimming the diameter raises pitch"],
    [C_SCI, "explains", A_THALAM, "Low internal damping and inharmonic overtones give the long shimmering ring"],
    [C_TERROIR, "shapes", T_CAST, "Silt-rich, plastic, refractory clay gives a smooth, crack-free mold"],
    [C_TERROIR, "shapes", A_THALAM, "Makers tune pairs to cut through drums in reverberant stone mandapams"],
    [C_TERROIR, "located_in", P_SMC, "The Cauvery alluvium and Chola temples surround Swamimalai"],
    [C_LORE, "contextualizes", A_THALAM, "The thalam is the Odhuvar's instrument for marking the tala of Tevaram hymns"],
    [C_LORE, "contextualizes", I_GUILD, "Shilpa canons distinguish the casters' panchaloha icons from bell-metal cymbals"],
    [I_GUILD, "practices", T_CAST, "Sthapathi households cast bell-metal cymbals beside their icons"],
    [I_GUILD, "practices", T_TUNE, "Specialist turners and tuners finish and match the pairs"],
    [I_GUILD, "trades", A_THALAM, "Temple orders, Kumbakonam bazaars, festival stalls and music dealers sell the pairs"],
    [I_GUILD, "located_in", P_SMC, "The workshops line the streets near the Swaminathaswamy temple"],
    [A_THALAM, "located_in", P_SMC, "Swamimalai lost-wax thalam are made and tuned in the town"],
    [X_TXT, "informs", C_LORE, "The Tevaram, Periya Puranam and Arangetru Kaathai ground the Odhuvar's cymbal lore"],
    [X_TXT, "mentions", A_THALAM, "Thalam and the golden cymbals of Thirukolakka appear in the hymns and hagiography"],
    [P_SMC, "associated_with", P_ICON, "The same Swamimalai casting quarter makes panchaloha icons"],
    [I_GUILD, "associated_with", I_ICON_GUILD, "Cymbal-making households belong to the hereditary sthapathi community"],
    [C_SCI, "associated_with", C_7822, "Both treat the 78:22 copper-tin bell bronze"],
    [C_TERROIR, "associated_with", C_VANDAL, "Both describe the Cauvery riverbed vandal clay used for molds"],
    [X_TXT, "associated_with", X_ARANG, "Both read the Silappadikaram Arangetru Kaathai"],
]

EDGE_LAYER = "material_culture"
EDGE_ERA = "Chola Era to Modern Era"
EDGE_EVIDENCE = "Ethnographic, Metallurgical and Literary Analysis"


def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    emb = resp.json()["embedding"]
    if len(emb) != 1024:
        raise ValueError(f"Expected 1024-dim embedding, got {len(emb)}")
    return emb


def load_dossier(d: dict) -> str:
    d["file"] = d["slug"] + ".md"
    path = os.path.join(DOSSIER_DIR, category_dir(d["category"]), d["file"])
    with open(path, encoding="utf-8") as f:
        return f.read()


def main():
    print("=== Phase 1: Load Canonical Markdown Dossiers ===")
    for d in DOSSIERS:
        d["content"] = load_dossier(d)
        print(f"Loaded dossier: {d['file']} ({len(d['content'])} chars)")

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    print("=== Phase 2: Lore Nodes Upsert ===")
    for d in DOSSIERS:
        props = json.dumps({"category": d["category"], "canonical_file": d["file"],
                            "lat": LAT, "lng": LNG,
                            "location": LOCATION,
                            "batch": BATCH})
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
    for src, rel, tgt, desc in EDGES:
        cur.execute("""
            SELECT 1 FROM lore_edges
            WHERE source_slug = %s AND relation_type = %s AND target_slug = %s
        """, (src, rel, tgt))
        if cur.fetchone() is None:
            cur.execute("""
                INSERT INTO lore_edges (source_slug, relation_type, target_slug, layer, era, description, evidence_source)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (src, rel, tgt, EDGE_LAYER, EDGE_ERA, desc, EDGE_EVIDENCE))
            print(f"Inserted edge: {src} -> {tgt} ({rel})")
        else:
            print(f"Edge exists: {src} -> {tgt} ({rel})")
    conn.commit()

    print("=== Phase 4: RAG Chunks Embedding ===")
    for d in DOSSIERS:
        slug = d["slug"]
        source_ref = d["sources"][0] if d["sources"] else "Oral Tradition"
        cur.execute("DELETE FROM rag_chunks WHERE node_slug = %s", (slug,))

        text_en = d["summary_en"] + " " + d["content"].strip()[:800]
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
    print(f"=== Harvester Complete! {len(DOSSIERS)} nodes, {len(EDGES)} edges, {2 * len(DOSSIERS)} chunks ===")


if __name__ == "__main__":
    main()
