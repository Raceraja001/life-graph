#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Whole Gooseberry Brine Pickling Uppilitta Nellikai & Ceramic Jar Sun-Maturation
Generated automatically.
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "UNL-01",
        "title": "Whole Amla Micro-Pricking, Rock-Salt Saturated Brine Immersion & Glazed Jaadi Anaerobic Pickling",
        "query": "How do the salt-curing households of the Sedapatti red loam valleys below the Nagamalai and Saptur ridges in Madurai district hold the native high-acid nellikai whole, round and unbroken for a full year on nothing but rock salt, saturated brine and a sealed glazed jaadi, with no honey, no sugar, no jaggery syrup, no candying, no vinegar and no sun-drying anywhere in the curing stage: grading hard heavy greenish-yellow six-ribbed fruit to a single thumb size so brine penetrates every berry at the same rate and setting aside any pulpy berry that would cloud the crock, lowering the graded fruit in a wicker scoop into rolling water for a slow count of sixty until the glossy surface wax crazes into a fine net and the ribs go briefly glassy and then quenching it at once in cold well water so this stays a scald and never a cooking and the flesh locks crisp, rolling every cooled berry under a flat palmyra-thorn studded paddle called the panai mulli sattuvam until roughly three dozen capillary channels run from skin down to the stone, since unpricked fruit cures only at the skin and rots at the core while cut or quartered fruit falls apart and is no longer uppilitta nellikai at all, bedding the pricked fruit in alternating layers with coarse kal uppu at one part salt to five parts fruit inside an uppu jaadi broken in by a week of plain brine and scoured with ash and never soap, flooding it with a saturated twenty-two percent brine boiled, skimmed, cooled overnight and strained until a test berry floats shoulder-high instead of sinking, pinning every fruit a full handspan below the brine line under a scalded granite kal eedu press stone resting on a palmyra-stalk cross lattice, and tying the neck shut under a doubled muslin tie and an inverted earthen plate so the crock sits undisturbed in the darkest corner of the house through forty days of Chithirai and Vaikasi while the liquor turns from clear to deep tea-brown as gallotannin leaches out and wild Lactobacillus drives the pH from 5.6 down to 3.4, after which the stone is lifted and the jar either smells cleanly sour-salt and is set for the year or smells yeasty and is poured away entire?",
        "expected_slugs": [
            "technology-whole-amla-blanching-rock-salt-brine-immersion-and-jaadi-anaerobic-curing"
        ]
    },
    {
        "id": "UNL-02",
        "title": "Brined Whole Amla Solar-Deck Glazing, Roasted Mustard-Fenugreek Dusting & Gingelly Sealing",
        "query": "Which Sedapatti second-stage finishing craft takes the forty-day cured whole berries back out of the uppu jaadi and makes them eatable rather than merely keepable, a glazing and not a drying to a brittle flake, with no sugar, no honey, no jaggery and no candying pan involved at any point: ladling the cured fruit out of the mother brine with a palmyra ladle and spreading it one layer deep on the swept flat granite kal thalam roof deck of the house at mid-morning, never on a cloth and never stacked, letting it bake in the hard rain-shadow glare until the surface goes matt and tight and then dunking the whole tray straight back into its own thaai uvar neer mother brine overnight, and repeating that veyil-and-brine alternation three or four times so each cycle wicks another film of salt liquor to the skin and dries it there until the berry builds a glassy cured rind from the outside in, the skin pleating into fine longitudinal wrinkles and the flesh clearing to translucent honey-gold while still passing the thumb test of denting and springing back, with any berry that cracks set aside for pounding into salt cakes; then dry-roasting coarse kadugu mustard on a thick clay kal chatti kept only for dry work until it pops and throws its sharp antimicrobial oil and roasting vendhayam fenugreek separately and slowly until it darkens just to coffee-brown and no further because a burnt fenugreek turns the whole jar bitter, pounding both with vara milagai and a lump of perungayam into a deliberately gritty temper dust rather than a fine flour so the fenugreek mucilage makes the brine cling to the fruit; and then rolling the glazed berries in that dust by hand in a wide bronze pan, repacking them into a smaller jaadi under the strained mother brine simmered down to two-thirds, and pouring a finger-thick float of raw uncooked nallennai gingelly oil on the surface as the seal, never heated and with nothing ever fried into it because a fried tempering carries water and burnt solids that would mould the jar by the second month, so that the spiced nelli oorugai then matures three further months in the dark under that oil cap while the roasted spice fractions migrate into the brine and the raw salt edge rounds out, the keeping agents being stated flatly as uppu, veyil and ennai?",
        "expected_slugs": [
            "technology-aerobic-solar-drying-and-wild-mustard-fenugreek-brine-tempering"
        ]
    },
    {
        "id": "UNL-03",
        "title": "Translucent Golden Whole Salted Nellikai Spheres, Dark Aged Brine Syrups & Spiced Pickles",
        "query": "What are the four finished eaten grades that come off the one fruit in the Sedapatti whole-berry brine craft, all of them defined by the gooseberry staying whole and round with nothing ground, nothing shredded to a flake and nothing sweetened: first the plain uppilitta nellikai itself, a thumb-sized sphere shrunk about a third from its green weight with its skin pleated into fine longitudinal wrinkles but still carrying the six vertical ribs and the faint stipple of the palmyra-thorn pricking pinholes, its flesh a clear translucent honey-gold around the pale six-angled stone when held up to the light, firm enough to dent under the thumb and spring back where a berry that stays dented has gone over, tasting salt first then a clean sharp sour then a long astringency that fades because most of the tannin has gone into the liquor, eaten whole as one or two berries mounded beside hot rice with a spoon of raw gingelly oil at noon or taken out of the jar in the field and sucked down to the stone at the end of a row; second the darker almost mahogany spiced nelli oorugai, the same berry after solar-deck glazing and a rolling in roasted mustard-fenugreek temper dust and three months under a raw gingelly oil cap, slick with oil and pungent with mustard and faintly bitter-sweet from the fenugreek, served by the single berry rather than the spoonful beside curd rice, kanji or a plain pepper rasam and the grade that actually leaves the valley for the Madurai mandis; third the thick near-black viscous uppu neer kasayam that collects at the bottom of an old jaadi after a year, a liquor of salt, fruit acid and leached gallotannin with no sugar in it anywhere so it is in no sense a murabba syrup, a spoon of it stirred into warm water for a worker coming in off the fields, a ladle used to sour a rasam or a kanji when tamarind is short, and a half-spoon given straight for slack bleeding gums, a dry mouth and a flat appetite, never thrown away and carried over by the cup to seed next season's brine; and fourth the hard dark nelli uppu kal cakes pounded from the cracked and over-glazed berries with coarse rock salt and black pepper and dried stone-solid on the deck, a piece riding in a fold of the waistcloth and sucked on a long cart haul against thirst and bleeding gums, so that the whole berry is the dish, the aged brine is the medicine and the cake is the road ration?",
        "expected_slugs": [
            "artifact-translucent-wrinkled-whole-salted-amla-berries-and-aged-spiced-nelli-oorugai"
        ]
    },
    {
        "id": "UNL-04",
        "title": "Glazed Dense Stoneware Uppu-Jaadi Crocks, Earthen Jar Covers & Breathable Muslin Neck Ties",
        "query": "What vessels, closures and weights make up the Sedapatti whole-fruit brine household toolkit, a kit with no grinding slab at its centre and no shredding scraper in it at all because every object in it exists to hold a round fruit motionless under a brine line in the dark: the thick-walled heavy dense high-fire glazed stoneware uppu jaadi with its ribbed belly, sharply drawn-in shoulder and short narrow neck that both bears the press stone and gives the smallest possible brine surface to the air, sized by the padi and standing one to five marakkal, its lead-free vitrified glaze uncorroded by a twenty-two percent brine held twelve months and leaching no metal into a cure sitting in salt and acid for a year, broken in by a week of plain brine standing in it and then scoured with wood ash and sand with soap never allowed near one and a jar that has held oil never reused for brine; the closure that is the craft's quiet argument, an inverted unglazed earthen mooddi thattu plate capped over the mouth and bound with a doubled mull thuni muslin neck tie lashed under the shoulder with cotton twine, sealed against flies, dust and splashed water yet deliberately breathable so the carbon dioxide of the early lactic ferment can bleed away, with nothing corked, nothing luted shut with mud and nothing buried in the ground since a corked jaadi in the first fortnight pushes its own cap off; the scalded river-rounded granite kal eedu press stones the size of two fists bearing down on a cross-lattice of palmyra leaf stalks cut to the jar's inner diameter to pin every berry a full handspan below the brine, scalded in boiling water before going in and never handled with oiled hands; and the rest of the kit being the palmyra-thorn pricking paddle, the long-handled wicker blanching scoop for the sixty-count scald, the swept open granite kal thalam roof deck used as the solar glazing floor, a thick clay kal chatti kept only for dry-roasting mustard and fenugreek with its small stone pounder, a wide bronze pan for rolling the glazed fruit in the temper dust, palmyra ladles, coconut-shell measures and a brass funnel for decanting aged liquor, under an absolute prohibition on every iron needle, iron knife, iron salting pan and tinned tray because gooseberry gallotannins strike an inky blue-black with ferric iron, so that only brass, bronze, stone, clay, palmyra and wood are permitted?",
        "expected_slugs": [
            "artifact-thick-stoneware-uppu-jaadi-crocks-and-muslin-cotton-neck-ties"
        ]
    },
    {
        "id": "UNL-05",
        "title": "Saturated Saline Hypertonic Dehydration, Astringent Tannin Leaching & Acidic Brine Fermentation",
        "query": "What are the three processes running simultaneously inside one sealed Sedapatti uppu jaadi that together explain the whole rule-set of the craft, read as food science rather than as nutrition: first hypertonic osmosis through the pricked skin, in which a saturated twenty-two percent brine amounting to roughly 4.5 molal sodium chloride stands far hypertonic to the gooseberry's cell sap so that across the cut surfaces of the palmyra-thorn capillary channels water leaves the parenchyma while sodium and chloride enter, the protoplast pulls away from the cell wall in frank plasmolysis, about a third of the fruit's free water is drawn out into the liquor, and the berry therefore firms and shrinks where a berry in weak brine would swell, waterlog and collapse, with water activity dropping to near 0.75 and so below the operating floor of moulds, osmophilic yeasts and Clostridium, which is why no sterilization, boiling or vinegar is needed at all, the sixty-count blanch having already crazed the surface wax and denatured polyphenol oxidase so the pricked flesh neither sheds brine nor browns enzymatically; second the solubilization and counter-diffusion of astringency, in which the fruit's hydrolysable gallotannins and ellagitannins including emblicanin and punigluconin are freely soluble in the salt phase and leach steadily out of the flesh along the same channels, darkening the liquor from clear through tea-brown to near-black across forty days while the fruit itself lightens, which is the measurable form of the kitchen statement that the thuvarppu moves out of the fruit and into the uvar neer so that a cured berry is far less puckering than a raw one while its spent brine tastes of almost nothing but tannin and salt, and which is also why dissolved tannin and ferric iron must never meet since they form the inky blue-black ferric-tannate complex; and third a halotolerant heterofermentative lactic ferment, in which wild Lactobacillus plantarum and L. brevis arriving on the fruit skin and in the unrefined rock salt metabolize the fruit's own residual sugars into lactic acid and throw carbon dioxide as they go, driving the pH from about 5.6 to 3.4 over the first fortnight, which is exactly why the closure must be a breathable muslin neck tie under an earthen plate rather than a cork or a mud lute and why every berry must stay fully submerged under the granite press stone since any fruit riding above the brine line grows a surface yeast film that spoils the jar, the three together constituting a multiple-hurdle preservation of salt, low water activity and lactic acidity, none sufficient alone, under which the ascorbate takes no long thermal load and is further spared by the gallotannin fraction acting as a sacrificial reducing partner?",
        "expected_slugs": [
            "concept-osmotic-hypertonic-tannin-solubilization-and-lactobacillus-acid-fermentation"
        ]
    },
    {
        "id": "UNL-06",
        "title": "Sedapatti Semi-Arid Red Sandy Loams, High Solar Glare & Native High-Acid Emblica Terroir",
        "query": "Why did the Sedapatti valleys of Madurai district become a country of whole-fruit brine pickling rather than of candied confections or of stone-ground relishes, answered from the soil, the cultivar that soil forces and the sky above the roof deck: a semi-arid Mullai floor of deep red sandy loam semmann and red ferruginous gravel regolith weathered in place from the charnockite and hornblende gneiss of the Nagamalai and the Saptur ridge rather than carried in as hill wash, free-draining to a fault and poor in nitrogen and organic carbon, carrying dry-garden millet, pulse and cotton and no irrigated fruit orchard at all, so that the gooseberry here is not a plantation crop but the long-lived country Emblica standing on field bunds, dry-garden borders, tank bunds and temple margins, often older than the house beside it; a cultivar consequence in which a tree stressed by thin nitrogen-poor fast-draining soil sets a berry that is small, hard, heavy and thick-fleshed at about one thumb across with six sharply drawn vertical ribs, a dense low-pectin flesh and a very high titratable acidity, nothing like the big soft watery grafted Banarasi, Krishna and Chakaiya orchard fruit of the plains nurseries, and this distinction being the entire basis of the craft because a dense low-pectin berry holds its sphere through a year in saturated brine while a watery high-pectin fruit waterlogs, splits at the ribs and disintegrates into the liquor inside a month, which is why households reject bought orchard fruit outright for a jaadi however large and cheap; a solar regime in which the valley sitting well back from both coasts in the Varushanad rain shadow gets Chithirai and Vaikasi afternoons near forty degrees under near-cloudless skies with low humidity and a punishing glare off the red soil, and crucially gets dry nights with no dew to speak of, which is the single fact that licenses leaving trays out on an open granite roof through a hot evening and dunking the fruit back into brine at leisure where a mist-bound Ghat-gap foothill town must carry every mat indoors before dark, so that high glare plus dry nights equals veyil cycling and veyil cycling is what glazes a whole brined berry translucent; and the decisive consequence that fruit this hard and this acid cannot be eaten raw in quantity yet equally need not be shredded, steamed or ground at all since it can simply be blanched, pricked, salted and held whole, the terroir handing this valley a jar of round pickled berries where the wet Ghat foothills got a relish and the honey-cliff country got a murabba?",
        "expected_slugs": [
            "concept-sedapatti-semi-arid-red-loam-foothills-and-wild-nellikai-orchard-terroir"
        ]
    },
    {
        "id": "UNL-07",
        "title": "Sangam Umanar Coastal Rock-Salt Caravans, Long Trans-Ghats Voyage Food & Scurvy Prevention Lore",
        "query": "What is the doctrine that ties the Sedapatti brine jar to the coast at one end and to the long road at the other, read from the buying side of the ancient salt trade rather than from the saltpan outward: the inland curing household as the bulk customer of the Umanar carters, who brought coarse unrefined kal uppu up by bullock cart from the Korkai, Uvari and Thoothukudi alams across the Vaigai plain to the weekly shandies of Thirumangalam and Sedapatti where households bought it by the marakkal against grain, chilli and sometimes space in the jar itself in the barter still quoted as uppe-nel-maari, with two consequences, that unrefined cart salt carries its own halotolerant lactic flora and a magnesium and calcium fraction which the households insist makes a crisper berry than clean modern salt so the raw material is itself part of the ferment, and decisively that the carts fixed the season since they came up in Panguni and Chithirai exactly as the country Emblica came in, making the pickling calendar in this valley the calendar of the salt carts as much as of the fruit; the counter-flow in which the finished cure went back out as the one provision on the market that would not spoil on a long haul, a whole brine-cured berry carrying almost no free water, no curd, no coconut milk, no dairy of any kind and no cooked or fried oil, so that where a vegetable curry or a yoghurt in the same bundle sours by afternoon a few uppilitta nellikai berries in a leaf twist and a lump of nelli uppu kal cake in a fold of the waistcloth come through a day, a week and a month unchanged, feeding the carter on the trans-Ghats pass roads running west toward Shenkottai and the Kerala coast, the pilgrim walking up to the Ghat shrines, the garrison on short rations and the Korkai pearl-diving and Muziris coasting crews on voyages of weeks with no fresh produce aboard; the classical medical lore of the recognisable cluster that overtakes men long on the road or long at sea of slack bleeding gums, loosening teeth, dry mouth, easy bruising and a heaviness no quantity of rice relieves, prescribed against with a carried sour salt fruit in the idiom of pulippu and uvarppu taste and dosha rather than of nutrition but amounting in effect to deliberate scurvy prevention since a salt-cured gooseberry is one of the very few ascorbate-bearing foods that survives a month in a cloth bundle in the heat, which is why the sucking cake is road medicine disguised as a snack and the half-spoon of aged liquor for bleeding gums is the same prescription in liquid form; and the household economics in which a full jaadi is the cheapest standing insurance in a dry-farming house, one Chithirai's bund gathering and one marakkal of cart salt with no fuel, no sugar and no cash outlay against a year of relish, ration and medicine?",
        "expected_slugs": [
            "concept-sangam-salt-cart-umana-mercantilism-and-long-voyage-sour-fruit-provisioning"
        ]
    },
    {
        "id": "UNL-08",
        "title": "Ancient Pandya Red Loam Upland Valley Block of South-Western Madurai District",
        "query": "Which old block and village cluster at lat 9.8000 lng 77.7800 in the south-western uplands of Madurai district in Tamil Nadu is the whole salt-cured gooseberry and jaadi pickle seat of the inland Pandya country, standing on a semi-arid Mullai floor of deep red sandy loam and ferruginous gravel pinched between the Nagamalai ridge and the Saptur and Varushanad outliers on the road running out of Madurai through Usilampatti and Peraiyur toward the western hills, drained by the Kottakudi and the short seasonal feeders of the Vaigai that run hard for a few weeks in the north-east monsoon and then stand dry for months; a rain-shadow settlement lying well back from both coasts whose Chithirai and Vaikasi afternoons burn near forty degrees under near-cloudless skies with a hard glare off the red soil and whose nights fall dry with no dew to speak of, a valley that can therefore leave brined fruit out on an open roof through the evening where a mist-bound foothill town cannot; a millet, pulse and cotton dry-garden country worked as punjai with tank and well patches and no fruit orchards at all, where the gooseberry is consequently not a crop but comes off long-lived country Emblica trees standing on field bunds, tank bunds, dry-garden borders and temple margins in every village and arrives as Chithirai headloads rather than graded market fruit, small, hard, heavy, six-ribbed and sharply acid and so exactly the berry that holds its shape through a year in saturated brine; historically an inland Pandya market tract between the Madurai plain and the western pass roads over toward Shenkottai, whose households were the inland customers of the Umanar salt carters and bought coarse kal uppu by the marakkal off bullock carts coming up from the Korkai, Uvari and Thoothukudi alams through the Thirumangalam weekly shandy, with the cured jars going back out along the same roads as carter and pilgrim provision; and still the valley whose inner house corners hold the ribbed glazed stoneware uppu jaadi rows with their scalded granite press stones, palmyra-stalk lattices and doubled muslin neck ties, whose palmyra-thorn pricking paddles hang on the wall and whose flat granite roof decks carry trays of brined whole berries out to glaze in the glare and back into the mother brine at dusk, the place where the native gooseberry is neither candied in honey nor ground on a stone but pricked, salted and kept whole and round for a year?",
        "expected_slugs": [
            "place-sedapatti-ancient-pandya-nelli-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Whole Gooseberry Brine Pickling Uppilitta Nellikai & Ceramic Jar Sun-Maturation")
    print(f"Model: {MODEL_NAME} | Dimension: 1024 | Total Queries: {len(BENCHMARK_QUERIES)}")
    print("=" * 80)

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    passed = 0
    total = len(BENCHMARK_QUERIES)

    for item in BENCHMARK_QUERIES:
        qid = item["id"]
        qtitle = item["title"]
        query = item["query"]
        expected = item["expected_slugs"]

        q_emb = get_embedding(query)
        cur.execute("""
            SELECT node_slug, 1 - (embedding <=> %s::vector) AS sim
            FROM rag_chunks
            ORDER BY embedding <=> %s::vector
            LIMIT 5;
        """, (q_emb, q_emb))
        rows = cur.fetchall()

        matched = False
        top_match = rows[0][0] if rows else "NONE"
        top_sim = rows[0][1] if rows else 0.0

        for rank, (r_slug, r_sim) in enumerate(rows):
            if r_slug in expected:
                matched = True
                status = "PASS" if rank == 0 else f"RANK-{rank+1}"
                print(f"[{qid}] {status} | Top: {top_match} ({top_sim:.4f}) | Expected: {expected}")
                if rank == 0:
                    passed += 1
                break
        if not matched:
            print(f"[{qid}] FAIL | Top: {top_match} ({top_sim:.4f}) | Expected: {expected}")

    print("=" * 80)
    acc = (passed / total) * 100
    print(f"Results: {passed}/{total} passed Top-1 ({acc:.1f}%)")
    print("=" * 80)
    if acc < 100.0:
        sys.exit(1)

if __name__ == "__main__":
    main()
