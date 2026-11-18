#!/usr/bin/env python3
"""
Harvester: Batch 80 Corpus 2 - Ancient Tamil Viralimalai Wild Peacock Feather Whisk (Mayilpeeli Chauri),
Cane-Framed Fan Weaving & Murugan Temple Regalia.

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
        "slug": "technology-molted-peacock-feather-sorting-and-silver-wire-bundle-binding",
        "category": "technology",
        "name_en": "Viralimalai Molted Peacock Feather Sorting & Silver-Wire Bundle Binding (Mayilpeeli Thokuppu & Velli Kambi Kattu)",
        "name_ta": "உதிர்ந்த மயில்பீலித் தரம்பிரித்தலும் வெள்ளிக் கம்பிச் சுருள் கட்டும்",
        "era": "Traditional Practice to Modern Era",
        "year_start": 1400,
        "year_end": 2026,
        "thinai": "Mullai / Kurinji",
        "summary_en": "How a Viralimalai mayilpeeli chauri whisk is made from feathers the peacocks shed themselves: gathering naturally molted train coverts after the breeding season under roost trees and on the Murugan temple hill, rejecting pulled feathers with bloody open quill tips (the peacock is a Schedule I bird under the Wildlife Protection Act); dusting, soapnut washing and shade drying; re-zipping barbs; grading eye feathers (peeli kann) into first and second grade, eyeless and neck feathers by eye condition and barbule length; stripping the lower rachis, laying a fan or rosette around a split rattan core; thread lashing and a tight close spiral of annealed 0.3-0.6 mm silver wire with locking bands, seated with lac in a silver ferrule; swing and light tests.",
        "summary_ta": "விராலிமலை மயில்பீலிச் சாமரம் செய்யும் முறை: இனப்பெருக்கக் காலத்துக்குப் பின் மயில்கள் தாமாக உதிர்க்கும் தோகை இறகுகளை அடையும் மரங்களின் கீழும் முருகன் கோயில் மலையிலும் சேகரித்தல்; பிடுங்கிய இறகுகளை ஒதுக்குதல்; தூசு நீக்கி, பூந்திக்கொட்டை நீரில் கழுவி நிழலில் உலர்த்துதல்; பீலிக் கண்ணின் நிலை, நுண்கிளை நீளம் கொண்டு முதல் தரம், இரண்டாம் தரம், கண் இல்லாப் பீலி எனத் தரம்பிரித்தல்; பிரம்புக் கருவைச் சுற்றி விசிறியாக அடுக்கி, நூலால் கட்டி, வெள்ளிக் கம்பியை நெருக்கமான சுருளாகச் சுற்றி, அரக்குடன் வெள்ளிப் பூணில் பொருத்துதல்.",
        "sources": [
            "Zi et al., Coloration strategies in peacock feathers, PNAS 100 (2003)",
            "Wildlife (Protection) Act, 1972 (India), Schedule I",
            "Field accounts of peacock-feather temple regalia work, Pudukkottai and Tiruchirappalli districts"
        ],
        "file": "technology-molted-peacock-feather-sorting-and-silver-wire-bundle-binding.md",
    },
    {
        "slug": "technology-cane-hoop-fan-weaving-and-carved-rosewood-handle-assembly",
        "category": "technology",
        "name_en": "Cane-Hoop Alavattam Fan Weaving & Carved Rosewood Handle Assembly (Alavattam Pinnal)",
        "name_ta": "பிரம்பு வளைய ஆலவட்ட விசிறிப் பின்னலும் செதுக்கிய ஈட்டிமரக் கைப்பிடி இணைப்பும்",
        "era": "Traditional Practice to Modern Era",
        "year_start": 1400,
        "year_end": 2026,
        "thinai": "Mullai / Kurinji",
        "summary_en": "Making the round processional alavattam fan-standard: soaking a 10-15 mm pirambu rattan rod, heat-bending it over a brazier around a wooden former into a 45-90 cm hoop closed with a resin-glued scarf joint; drilling a central boss and lashing 16, 24 or 32 split-cane radial spokes under slight outward pre-load; radial over-under and twined (murukku) ring weaving of cane strips, silk and zari from boss to rim; setting graded peacock eye-feathers into the twined rim as a halo, tied with silver wire and lac; facing the disc with silk or a silver vel-and-peacock plate; turning and carving a rosewood (eetti, Dalbergia latifolia) handle and sectioned processional pole, pinned with brass rivets and silver collars.",
        "summary_ta": "ஊர்வல ஆலவட்டம் செய்தல்: பிரம்புக் கழியை நீரில் ஊறவைத்து, கும்முட்டி நெருப்பில் சூடாக்கி மர அச்சில் வளைத்து வளையமாக்குதல்; நடுக் குமிழில் பிரம்பு ஆரக்கம்பிகளைப் பொருத்துதல்; பிரம்பு நார், பட்டு, ஜரிகை நூலால் நடுவிலிருந்து விளிம்பு வரை வட்டப் பின்னல், முறுக்குப் பின்னல் செய்தல்; விளிம்பில் மயில்பீலிக் கண்களை ஒளிவட்டமாகப் பொருத்துதல்; பட்டுத் துணி அல்லது வேல்-மயில் வெள்ளித் தகட்டால் முகப்பு; கடைந்து செதுக்கிய ஈட்டிமரக் கைப்பிடியும் ஊர்வலக் கம்பும் இணைத்தல்.",
        "sources": [
            "Dransfield and Manokaran (eds.), Rattans, PROSEA 6 (1993)",
            "Office of the Development Commissioner (Handicrafts), Tamil Nadu cane and bamboo craft documentation",
            "Murugan temple processional regalia accounts, central Tamil Nadu"
        ],
        "file": "technology-cane-hoop-fan-weaving-and-carved-rosewood-handle-assembly.md",
    },
    {
        "slug": "artifact-viralimalai-iridescent-mayilpeeli-chauris-and-temple-alavattam-fans",
        "category": "artifact",
        "name_en": "Viralimalai Iridescent Mayilpeeli Chauris & Temple Alavattam Fans",
        "name_ta": "விராலிமலை ஒளிரும் மயில்பீலிச் சாமரங்களும் கோயில் ஆலவட்டங்களும்",
        "era": "Medieval to Modern Era",
        "year_start": 1400,
        "year_end": 2026,
        "thinai": "Kurinji / Mullai",
        "summary_en": "The peacock-feather regalia of the Viralimalai Murugan temple: the silver-ferruled mayilpeeli chauri or chamaram whisk waved before Murugan at deeparadhanai as one of the sixteen royal honours (shodasa upachara), the round alavattam fan-standard carried in pairs on poles beside the processional image, small mayil visiri hand fans, peacock-feather kavadi bundles for Thaipusam and Panguni Uthiram, and peeli garlands; anatomy of head, wire binding, embossed ferrule, rosewood handle, disc, feather halo and vel finial; marks of a good piece - matched eyes, dense barbules, tight binding, flat disc, shed feathers only; meaning as Murugan's peacock mount and the Kurinji bird; pilgrim stalls at the hill foot and care.",
        "summary_ta": "விராலிமலை முருகன் கோயிலின் மயில்பீலி விருதுகள்: தீபாராதனையில் முருகனுக்கு வீசும் வெள்ளிப் பூண் மயில்பீலிச் சாமரம், ஊர்வலத்தில் இருபுறமும் ஏந்தும் ஆலவட்டம், மயில் விசிறி, தைப்பூசம், பங்குனி உத்திரக் காவடிக்கான மயில்பீலிக் கட்டுகள், பீலி மாலை; தலை, கம்பிக் கட்டு, புடைப்புப் பூண், ஈட்டிமரக் கைப்பிடி; நல்ல சாமரத்தின் அடையாளங்கள்; முருகனின் மயில் வாகனமும் குறிஞ்சிப் பறவையுமான பொருள்; மலையடிவாரக் கடைகள்.",
        "sources": [
            "Kachiyappa Sivachariyar, Kanda Puranam",
            "Temple ritual manuals on the shodasa upachara",
            "Field accounts of Murugan temple processions, Pudukkottai and Tiruchirappalli districts"
        ],
        "file": "artifact-viralimalai-iridescent-mayilpeeli-chauris-and-temple-alavattam-fans.md",
    },
    {
        "slug": "artifact-silver-embossed-whisk-ferrules-and-rattan-framing-needles",
        "category": "artifact",
        "name_en": "Silver-Embossed Whisk Ferrules (Velli Poon) & Rattan Framing Needles",
        "name_ta": "வெள்ளிப் புடைப்புச் சாமரப் பூண்களும் பிரம்புச் சட்ட ஊசிகளும்",
        "era": "Medieval to Modern Era",
        "year_start": 1400,
        "year_end": 2026,
        "thinai": "Mullai / Kurinji",
        "summary_en": "The fittings and tools behind peacock regalia: the velli poon silver ferrule, a tapered tube of 0.4-0.8 mm sheet silver made by repoussé on a bed of lac-and-brick-dust pitch, chased with the vel, spread-tailed peacock, cock, lotus and bead rows, rolled on a mandrel, silver-soldered, fitted with collar and socket, pickled in tamarind and listed by weight in temple jewel registers; silver binding wire drawn through a steel draw-plate; and the binder's and cane weaver's toolkit - bone (elumbu oosi) and brass framing needles, awl (thamar), rattan splitting knife, slotted cane-width gauge, wire pliers, bending former, charcoal brazier, lac pot, sand tray and grading cloth.",
        "summary_ta": "மயில்பீலி விருதுகளின் பொருத்துகளும் கருவிகளும்: அரக்குப் படுக்கையில் புடைப்பு வேலை செய்து வேல், மயில், சேவல், தாமரை உருவங்கள் செதுக்கி, உருட்டிப் பற்றவைத்த வெள்ளிப் பூண்; இழுப்புத் தகட்டில் இழுத்த வெள்ளிக் கம்பி; எலும்பு ஊசி, பித்தளை ஊசி, தமர், பிரம்புக் கத்தி, அளவுப் பலகை, குறடு, வட்ட அச்சு, கும்முட்டி, அரக்குக் கிண்ணம்.",
        "sources": [
            "Untracht, Jewelry Concepts and Technology (1982)",
            "Untracht, Traditional Jewelry of India (1997)",
            "Office of the Development Commissioner (Handicrafts), Tamil Nadu silver and cane craft notes"
        ],
        "file": "artifact-silver-embossed-whisk-ferrules-and-rattan-framing-needles.md",
    },
    {
        "slug": "concept-structural-coloration-barbule-melanin-crystal-optics-and-flexural-compliance",
        "category": "concept",
        "name_en": "Structural Coloration, Barbule Melanin-Crystal Optics & Flexural Compliance of Peacock Feathers",
        "name_ta": "மயில் இறகின் கட்டமைப்பு நிறம், நுண்கிளை மெலனின் படிக ஒளியியல் மற்றும் வளைவு நெகிழ்வு",
        "era": "Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "Kurinji / Mullai",
        "summary_en": "The physics of the peacock eye-feather: its blue, green, yellow and brown come not from pigment but from a two-dimensional photonic crystal of 110-130 nm melanin rods and air channels in keratin barbules, with lattice spacing about 140 nm for blue, 150 nm green, 165 nm yellow and 185 nm brown (Zi et al. 2003), Bragg reflection and Fabry-Perot interference; melanin absorbs stray light; curved barbules give angle-dependent iridescence; long dense barbules make first-grade eyes; colour lost by crushing, wetting or insect damage; and the flexural compliance of the beta-keratin rachis, a sandwich of hard cortex and foam medulla, tapered and changing from round to square section, viscoelastic recovery, and why binders bind on the stiff lower shaft around a rattan core.",
        "summary_ta": "மயில் பீலிக் கண்ணின் இயற்பியல்: நீலம், பச்சை, மஞ்சள், பழுப்பு நிறங்கள் சாயத்தால் அல்ல; கெரட்டின் நுண்கிளைகளில் மெலனின் கம்பிகளும் காற்றுத் துளைகளும் சீராக அமைந்த இருபரிமாண ஒளிப் படிகத்தால் தோன்றும் கட்டமைப்பு நிறம்; இடைவெளி மாறுவதால் நிறம் மாறுதல்; வளைந்த நுண்கிளைகளால் பார்வைக் கோணத்திற்கேற்ப மின்னும் ஒளிர்வு; இறகுத் தண்டின் கடின வெளிப்புறம், நுரை உட்பகுதி கொண்ட வளைவு நெகிழ்வு; கட்டுநர் தடித்த அடித்தண்டில் கட்டுவதன் காரணம்.",
        "sources": [
            "Zi et al., Coloration strategies in peacock feathers, PNAS 100 (2003)",
            "Yoshioka and Kinoshita, iridescent color of peacock feathers, Forma 17 (2002)",
            "Wang and Meyers, feather structure and mechanics, Advanced Science (2017)"
        ],
        "file": "concept-structural-coloration-barbule-melanin-crystal-optics-and-flexural-compliance.md",
    },
    {
        "slug": "concept-viralimalai-granite-hillock-thorn-forest-sanctuary-and-peacock-roosting-terroir",
        "category": "concept",
        "name_en": "Viralimalai Granite Hillock, Thorn Forest Sanctuary & Peacock Roosting Terroir",
        "name_ta": "விராலிமலை கருங்கல் குன்று, முள்காட்டுப் புகலிடம் மற்றும் மயில் அடையும் நிலச்சூழல்",
        "era": "Geological to Modern Era",
        "year_start": -10000,
        "year_end": 2026,
        "thinai": "Kurinji / Mullai / Marutham",
        "summary_en": "The landscape that makes Viralimalai a peacock haven: a bare Precambrian granite and gneiss inselberg rising from a plain of red sandy loam and laterite in Pudukkottai district; semi-arid climate with 700-900 mm mostly north-east monsoon rain; thorn scrub of Acacia, Prosopis juliflora, Ziziphus and avaram, reserve forest patches, and tamarind, banyan, neem and palmyra groves around tanks; Indian peafowl food, water, cover and dusk roosts in tall trees, protection as India's national bird and Murugan's bird, and temple grain feeding; the post-breeding molt season when shed eye-feathers collect under roosts; other wildlife; and pressures from Prosopis, highway growth, crop conflict, poisoning and stray dogs.",
        "summary_ta": "விராலிமலையை மயில் புகலிடமாக்கும் நிலச்சூழல்: செம்மண் சமவெளியில் எழும் தொன்மையான கருங்கல் குன்று; வடகிழக்குப் பருவமழை சார்ந்த வறண்ட காலநிலை; கருவேலம், சீமைக்கருவேலம், இலந்தை, ஆவாரம் கொண்ட முள்காடு, காப்புக்காடுகள், ஏரிக்கரைப் புளி, ஆல், வேம்பு, பனைத் தோப்புகள்; மயில்களுக்கு உணவு, நீர், மறைவு, இரவில் அடையும் உயர் மரங்கள்; தேசியப் பறவை, முருகனின் பறவை என்ற பாதுகாப்பு; உதிர்வுக் காலத்தில் அடையும் மரங்களின் கீழ் பீலிகள் சேருதல்.",
        "sources": [
            "Geological Survey of India, Pudukkottai district resource map",
            "Ali and Ripley, Handbook of the Birds of India and Pakistan",
            "Pudukkottai District Gazetteer"
        ],
        "file": "concept-viralimalai-granite-hillock-thorn-forest-sanctuary-and-peacock-roosting-terroir.md",
    },
    {
        "slug": "concept-arunagirinathar-thiruppugazh-hymns-and-murugan-peacock-mount-mayil-vaganam-lore",
        "category": "concept",
        "name_en": "Arunagirinathar's Thiruppugazh Hymns & the Lore of Murugan's Peacock Mount (Mayil Vaganam)",
        "name_ta": "அருணகிரிநாதரின் திருப்புகழும் முருகனின் மயில் வாகனக் கதைகளும்",
        "era": "Medieval to Modern Era",
        "year_start": 1400,
        "year_end": 2026,
        "thinai": "Kurinji",
        "summary_en": "Arunagirinathar, the fifteenth-century poet-saint of Tiruvannamalai, saved by Murugan from his leap off the temple tower and given the word Muthai; his Thiruppugazh in chandam rhythms (about 1,300 surviving of a traditional 16,000), Kandar Anubhuti, Kandar Alankaram and the Vel, Mayil and Seval Viruttams; the tradition that Murugan guided him, lost on the way to Vayalur, to Viralimalai where he sang; Kanda Puranam lore of the vel splitting Surapadman's mango tree into the peacock mount and the cock banner; the peacock with a snake under foot, Paravani; how hymns shape whisk waving, alavattam processions and peacock kavadis; and Viralimalai's cheroot offering and Kuravanji.",
        "summary_ta": "திருவண்ணாமலை அருணகிரிநாதர்: கோபுரத்திலிருந்து விழுந்தபோது முருகன் காத்து 'முத்தை' என அடியெடுத்துக் கொடுத்தது; சந்தத் திருப்புகழ், கந்தர் அனுபூதி, கந்தர் அலங்காரம், வேல் விருத்தம், மயில் விருத்தம், சேவல் விருத்தம்; வயலூர் வழியில் வழிதவறிய அவரை முருகன் விராலிமலைக்கு அழைத்துச் சென்ற மரபு; சூரபத்மனை வேல் பிளந்து மயிலும் சேவலும் ஆனது; மயில் வாகனம்; சாமரம், ஆலவட்டம், மயில் காவடி; விராலிமலை சுருட்டு நைவேத்தியம், குறவஞ்சி.",
        "sources": [
            "Arunagirinathar, Thiruppugazh, ed. V. S. Chengalvaraya Pillai",
            "Zvelebil, Tamil Traditions on Subrahmanya-Murugan (1991)",
            "Clothey, The Many Faces of Murukan (1978)"
        ],
        "file": "concept-arunagirinathar-thiruppugazh-hymns-and-murugan-peacock-mount-mayil-vaganam-lore.md",
    },
    {
        "slug": "institution-viralimalai-traditional-temple-regalia-craftsmen-and-sanctuary-custodians",
        "category": "institution",
        "name_en": "Viralimalai Traditional Temple Regalia Craftsmen & Peacock Sanctuary Custodians",
        "name_ta": "விராலிமலை பாரம்பரியக் கோயில் விருது அணிகலக் கைவினைஞர்களும் மயில் புகலிடக் காவலர்களும்",
        "era": "Medieval to Modern Era",
        "year_start": 1400,
        "year_end": 2026,
        "thinai": "Kurinji / Mullai",
        "summary_en": "The people and bodies behind Viralimalai peacock regalia: village feather gatherers and Narikuravar traders who sell shed feathers by count and grade; family workshops of feather binders, cane weavers, rosewood turners, thattar silversmiths and embroiderers; the Shanmuganathar temple that orders chauris and alavattams before Vaikasi Visakam, Skanda Sashti and Thaipusam, accepts devotees' nercchai vows and lists silver regalia in its jewel registers; the Tamil Nadu HR&CE Department administering the temple; the Forest Department enforcing the Wildlife Protection Act against plucking, poisoning and trade; villagers' custom of guarding Murugan's birds and temple grain feeding; pilgrim stalls and the ban on feather export.",
        "summary_ta": "விராலிமலை மயில்பீலி விருதுகளுக்குப் பின்னால் உள்ளவர்கள்: உதிர்ந்த பீலி சேகரிக்கும் கிராமக் குடும்பங்கள், நரிக்குறவர் வணிகர்கள்; பீலி கட்டுநர், பிரம்பு பின்னுநர், மரக் கடைசல்காரர், தட்டார் வெள்ளிக் கொல்லர் குடும்பப் பட்டறைகள்; திருவிழாக்களுக்கு சாமரமும் ஆலவட்டமும் வாங்கும் சண்முகநாதர் கோயில், நேர்த்திக்கடன்கள், நகைப் பதிவேடு; இந்து சமய அறநிலையத் துறை; வனத்துறை வனவுயிர்ச் சட்டம்; முருகனின் மயில்களைக் காக்கும் ஊர் மரபு.",
        "sources": [
            "Tamil Nadu Hindu Religious and Charitable Endowments Act, 1959",
            "Wildlife (Protection) Act, 1972",
            "Pudukkottai District Gazetteer"
        ],
        "file": "institution-viralimalai-traditional-temple-regalia-craftsmen-and-sanctuary-custodians.md",
    },
    {
        "slug": "place-viralimalai-ancient-cholanadu-peacock-haven",
        "category": "place",
        "name_en": "Viralimalai - Ancient Cholanadu Peacock Haven",
        "name_ta": "விராலிமலை — பண்டைய சோழநாட்டு மயில் புகலிடம்",
        "era": "Early Historic to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai / Kurinji",
        "summary_en": "Viralimalai, a town at lat 10.60 lng 78.54 in Pudukkottai district on the Tiruchirappalli-Madurai highway about 30 km south-west of Tiruchirappalli, with a granite hillock crowned by the Shanmuganathar Murugan temple reached by a long flight of steps where wild peacocks walk; near Kodumbalur, seat of the Irukkuvel chiefs allied to the Cholas, with its Muvar Koil; praised in Arunagirinathar's Thiruppugazh; later under the Pudukkottai Tondaimans and a zamindari, known for temple dancers and the Viralimalai Kuravanji; festivals Vaikasi Visakam, Skanda Sashti, Thaipusam and Panguni Uthiram; nearby Sittannavasal, Narthamalai and Vayalur.",
        "summary_ta": "விராலிமலை: புதுக்கோட்டை மாவட்டத்தில், திருச்சி–மதுரை நெடுஞ்சாலையில், திருச்சிக்குத் தென்மேற்கே சுமார் 30 கி.மீ.; காட்டு மயில்கள் உலவும் படிகளுடன் சண்முகநாதர் முருகன் கோயில் கொண்ட கருங்கல் குன்று; அருகில் சோழர்களின் நட்பு இருக்குவேளிர் தலைநகர் கொடும்பாளூர் மூவர் கோயில்; அருணகிரிநாதர் திருப்புகழில் பாடப்பெற்றது; புதுக்கோட்டை தொண்டைமான் ஆட்சி, ஜமீன்; விராலிமலைக் குறவஞ்சி; வைகாசி விசாகம், கந்த சஷ்டி, தைப்பூசம், பங்குனி உத்திரம்.",
        "sources": [
            "Pudukkottai District Gazetteer; A Manual of the Pudukkottai State",
            "Archaeological Survey of India, Kodumbalur Muvar Koil",
            "Arunagirinathar, Thiruppugazh"
        ],
        "file": "place-viralimalai-ancient-cholanadu-peacock-haven.md",
    },
    {
        "slug": "text-sangam-thirumurugarruppadai-and-thiruppugazh-on-dancing-peacocks-and-feather-whisks",
        "category": "text",
        "name_en": "Sangam Thirumurugarruppadai and Thiruppugazh on Dancing Peacocks and Feather Whisks",
        "name_ta": "திருமுருகாற்றுப்படை, சங்க இலக்கியம், திருப்புகழ் ஆகியவற்றில் ஆடும் மயிலும் பீலிச் சாமரமும்",
        "era": "Sangam Period to Medieval Era",
        "year_start": -300,
        "year_end": 1500,
        "thinai": "Kurinji",
        "summary_en": "Peacocks in Tamil literature: Sangam Kurinji poems in Kuruntokai, Natrinai, Akananuru, Ainkurunuru and Kalittokai where peacocks dance on hill rocks at the coming of rain clouds and a woman's hair is likened to the peacock's tail; the Purananuru story of Vel Pekan of the Palani hills who wrapped a shivering peacock in his shawl, praised by Paranar; Nakkeerar's Thirumurugarruppadai guiding devotees to Murugan's six shrines with velan veriyattu hill worship and his emblems; kavari whisks and alavattam fans as royal honours in Mullaippattu, Nedunalvadai and the Cilappatikaram, adopted into temple worship; Arunagirinathar's Thiruppugazh and Mayil Viruttam on the peacock mount; Kavadi Chindu songs and mayile rhymes.",
        "summary_ta": "தமிழ் இலக்கியத்தில் மயில்: குறுந்தொகை, நற்றிணை, அகநானூறு, ஐங்குறுநூறு, கலித்தொகையில் கார்மேகம் கண்டு மலைப்பாறையில் ஆடும் மயில், மயில் தோகை போன்ற கூந்தல்; குளிரில் நடுங்கிய மயிலுக்குப் போர்வை ஈந்த வையாவிக் கோப்பெரும் பேகன் பற்றிய புறநானூறு; நக்கீரரின் திருமுருகாற்றுப்படை, ஆறுபடை வீடுகள், வேலன் வெறியாட்டு; முல்லைப்பாட்டு, நெடுநல்வாடை, சிலப்பதிகாரத்தில் கவரி, ஆலவட்டம்; திருப்புகழ், மயில் விருத்தம்; காவடிச் சிந்து, மயிலே மயிலே பாடல்கள்.",
        "sources": [
            "Nakkeerar, Thirumurugarruppadai, in Pattuppattu, ed. U. V. Swaminatha Iyer",
            "Hart and Heifetz (trans.), Purananuru (1999)",
            "Ramanujan, The Interior Landscape (1967)"
        ],
        "file": "text-sangam-thirumurugarruppadai-and-thiruppugazh-on-dancing-peacocks-and-feather-whisks.md",
    },
]

T1 = "technology-molted-peacock-feather-sorting-and-silver-wire-bundle-binding"
T2 = "technology-cane-hoop-fan-weaving-and-carved-rosewood-handle-assembly"
A1 = "artifact-viralimalai-iridescent-mayilpeeli-chauris-and-temple-alavattam-fans"
A2 = "artifact-silver-embossed-whisk-ferrules-and-rattan-framing-needles"
C1 = "concept-structural-coloration-barbule-melanin-crystal-optics-and-flexural-compliance"
C2 = "concept-viralimalai-granite-hillock-thorn-forest-sanctuary-and-peacock-roosting-terroir"
C3 = "concept-arunagirinathar-thiruppugazh-hymns-and-murugan-peacock-mount-mayil-vaganam-lore"
I1 = "institution-viralimalai-traditional-temple-regalia-craftsmen-and-sanctuary-custodians"
P1 = "place-viralimalai-ancient-cholanadu-peacock-haven"
X1 = "text-sangam-thirumurugarruppadai-and-thiruppugazh-on-dancing-peacocks-and-feather-whisks"

# (source, relation, target, layer, era, description, evidence)
EDGES = [
    (T1, "precedes", T2, "material_culture", "Traditional to Modern Era",
     "Graded, bound feather bundles go on to be set into alavattam rims and mounted on handles", "Workshop Practice"),
    (T1, "uses", A2, "material_culture", "Traditional to Modern Era",
     "Silver wire, ferrules, lac pot, sand tray and grading cloth are used to bind and seat the chauri", "Workshop Practice"),
    (T2, "uses", A2, "material_culture", "Traditional to Modern Era",
     "Bone and brass framing needles, cane gauge, splitting knife and former shape the cane hoop and weave", "Workshop Practice"),
    (T1, "produces", A1, "material_culture", "Traditional to Modern Era",
     "Silver-wire-bound eye-feather bundles become temple mayilpeeli chauris", "Craft Documentation"),
    (T2, "produces", A1, "material_culture", "Traditional to Modern Era",
     "Cane-hoop weaving and rosewood handles produce alavattam fan-standards and hand fans", "Craft Documentation"),
    (C1, "explains", T1, "knowledge", "Modern Era",
     "Barbule photonic-crystal optics explain grading eye-feathers by barbule length and brightness", "Biophotonics Literature"),
    (C1, "explains", A1, "knowledge", "Modern Era",
     "Structural colour and iridescence explain the shimmer of chauris in temple lamp light", "Biophotonics Literature"),
    (C1, "explains", T2, "knowledge", "Modern Era",
     "Rachis flexural compliance explains how rim feathers keep the alavattam halo shape", "Feather Biomechanics"),
    (C2, "supplies", T1, "geography", "Traditional to Modern Era",
     "Roosts in the Viralimalai thorn scrub and temple hill supply naturally molted feathers", "Field Documentation"),
    (C2, "shapes", I1, "economy", "Pre-colonial to Modern Era",
     "Sanctuary landscape and wildlife protection shape the gatherers' and custodians' work", "Forest Department Notes"),
    (C2, "located_in", P1, "geography", "Geological to Modern Era",
     "The granite hillock and thorn forest surround the town of Viralimalai", "District Gazetteer"),
    (C3, "contextualizes", A1, "religious", "Medieval to Modern Era",
     "Murugan's peacock mount lore gives the feather whisk and alavattam their ritual meaning", "Temple Tradition"),
    (C3, "contextualizes", I1, "religious", "Medieval to Modern Era",
     "Belief in peacocks as Murugan's birds underlies local custody of the flocks", "Ethnography"),
    (C3, "associated_with", P1, "religious", "Medieval Era",
     "Arunagirinathar is said to have been guided to Viralimalai by Murugan and sang Thiruppugazh there", "Thiruppugazh Tradition"),
    (I1, "located_in", P1, "geography", "Medieval to Modern Era",
     "Regalia workshops, the Shanmuganathar temple and pilgrim stalls operate at Viralimalai", "Field Documentation"),
    (I1, "trades", A1, "economy", "Traditional to Modern Era",
     "Chauris and alavattams are ordered by the temple and sold at pilgrim and festival stalls", "Field Documentation"),
    (I1, "practices", T1, "social", "Traditional to Modern Era",
     "Family workshops pass down feather grading and silver-wire binding", "Ethnography"),
    (T1, "located_in", P1, "geography", "Traditional to Modern Era",
     "Feather gathering and binding are practised around the Viralimalai hill", "Field Documentation"),
    (A1, "located_in", P1, "geography", "Medieval to Modern Era",
     "Peacock regalia are used in the Viralimalai Murugan temple", "Field Documentation"),
    (X1, "documents", C3, "literary", "Sangam Period to Medieval Era",
     "Thirumurugarruppadai and Thiruppugazh record Murugan's hill worship and peacock mount", "Literary Sources"),
    (X1, "documents", A1, "literary", "Sangam Period to Medieval Era",
     "Sangam and epic texts record whisks and fans as royal and divine honours", "Literary Sources"),
    (X1, "associated_with", P1, "literary", "Medieval Era",
     "Thiruppugazh hymns name the Viralimalai shrine", "Thiruppugazh"),
    (A1, "associated_with", "artifact-mayil-peeli-visiri-peacock-feather-fans-and-medicinal-vettiver-hand-fans", "material_culture", "Traditional to Modern Era",
     "Viralimalai temple chauris compared with household mayil peeli visiri fans", "Craft Comparison"),
    (A1, "associated_with", "artifact-ven-chamarai-silver-mounted-yak-tail-whisks-and-twin-alavattam-standards", "material_culture", "Medieval to Modern Era",
     "Peacock-feather and yak-tail chamaram are paired temple whisks and alavattam standards", "Craft Comparison"),
    (I1, "associated_with", "institution-temple-alavattam-chamaram-service-tenures-and-thanneer-pandal-visiri-dharmam", "social", "Medieval to Modern Era",
     "Temple fan and whisk service tenures parallel Viralimalai regalia custody", "Temple Records"),
    (C3, "associated_with", "char-arunagirinathar", "religious", "Medieval Era",
     "The poet-saint Arunagirinathar, author of Thiruppugazh", "Thiruppugazh"),
    (X1, "associated_with", "text-classical-tamil-tirumurugarruppadai-and-sangam-canons-on-panakam-ambrosia", "literary", "Sangam Period",
     "Companion node reading Thirumurugarruppadai for Murugan offerings", "Literary Comparison"),
    (X1, "associated_with", "text-silappadikaram-and-chola-inscriptions-on-ven-chamarai-alavattam-and-visiri", "literary", "Sangam Period to Chola Era",
     "Companion text node on chamarai, alavattam and visiri in epic and inscriptions", "Literary Comparison"),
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
                 "batch": 80, "corpus": 2}
        if d["category"] == "place":
            props.update({"lat": 10.6000, "lng": 78.5400,
                          "region": "Mullai / Kurinji, Viralimalai Granite Sanctuary, Pudukkottai District"})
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
