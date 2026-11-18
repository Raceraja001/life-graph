#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Country Brown Sugar Nattu Sarkarai & Sugarcane Mill Hydraulics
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
        "id": "NSK-01",
        "title": "Three Standing Charnockite Rollers with Chevron Picking, Crown Wheel and Lantern Pinion, Bronze Trash-Plate Scraper & Double-Pass Imbibition Expression",
        "query": "How does the Mohanur Cauvery-riverfront crushing stage work as an upright three-roller granite mill rather than a sunken mortar-and-pestle expeller, with three standing charnockite gneiss rollers about ninety centimetres tall and fifty-five across chisel-dressed with shallow chevron picking so the stalk is gripped and drawn and not merely squeezed, stood plumb in a sunken stone bed and turned at two to three revolutions a minute by a four-metre bullock sweep beam through a hardwood crown wheel and lantern pinion whose mortised vengai and portia cogs are knocked out and replaced tooth by tooth, the journals running on vengai bearing blocks bedded in castor oil with a fixed bronze trash-plate scraper stripping crushed fibre off the roller face, and the distinguishing double-pass expression in which first-mill bagasse is spread, sprayed with warm imbibition water and re-fed to lift recovery from fifty-odd percent to between sixty-five and seventy-two percent of cane weight before the juice runs down a lime-rendered channel to a riverside settling tank at eighteen to twenty-one degrees Brix?",
        "expected_slugs": [
            "technology-vertical-granite-roller-sugarcane-crushing-and-juice-expression"
        ]
    },
    {
        "id": "NSK-02",
        "title": "Four-Pan Falling Gradient of Kaaychal, Thelivu, Izhuppu and Urasal, Okra-Led Almost Lime-Free Clarification & The Figure-of-Eight Rubbing Stroke",
        "query": "Which Mohanur boiling-shed stage runs a four-pan line of kaaychal, thelivu, izhuppu and urasal pans in one clay-luted flue over a bagasse-fired tunnel hearth so strained juice walks down a falling temperature gradient from furnace mouth to chimney end, clarifies with bruised okra stalks steeped overnight to a slippery mucilage sap ladled in cold at the first boil so gums, chlorophyll, waxes and field soil knit into a grey floating raft lifted off in three successive skims with a perforated long-handled scum ladle and with no sulphur and no bleaching clay, strikes deliberately low at a hundred and eight to a hundred and twelve degrees Celsius against the hundred and sixteen to hundred and twenty of block jaggery while holding the invert fraction at eight to twelve percent instead of suppressing it, and then lifts the strike into a shallow granite rubbing trough where two hands work hardwood scraping paddles in a continuous figure-of-eight rubbing stroke that shears the setting mass into discrete polycrystalline grains before they are broken over a bamboo screen, sun-finished to two or three percent moisture and graded through three bamboo sieves?",
        "expected_slugs": [
            "technology-multi-pan-open-hearth-juice-clarification-and-amorphous-nattu-sarkarai-granulation"
        ]
    },
    {
        "id": "NSK-03",
        "title": "Uthiri Nattu Sarkarai in Three Screened Grades by Brass Padi and Twenty-Padi Marakkal, Karumbu Paagu, Thread-Grown Panamkandu & the Hot Nurukku Crumble",
        "query": "What saleable range comes out of the Mohanur rubbing sheds, counted and priced by grain size and colour rather than block weight, running from uthiri nattu sarkarai of free-flowing golden-amber granules at two to three percent moisture carrying their whole mother liquor and screened into a fine dusting grade for sweets, a medium table grade sold by the brass padi and the twenty-padi marakkal and a coarse gritty grade for coffee shops with colour from pale honey through prized deep amber to dark ratoon-season grain, through karumbu paagu thick cane syrup struck short of granulation and stored in glazed jars and panamkandu translucent cane syrup crystals grown ten to fourteen days on jute threads hung in cooling earthen crystallisers, to golden khandasari slabs, sarkarai urundai balls bound with grated coconut and cardamom and the hot fresh nurukku crumble tasted straight off the trough, every grade hygroscopic and caking above sixty-five percent relative humidity so it is packed warm into palmyra-leaf kottan baskets lined with dry cane leaf and never stored next to salt?",
        "expected_slugs": [
            "artifact-golden-amber-loose-granulated-nattu-sarkarai-and-solid-crystallized-panamkandu"
        ]
    },
    {
        "id": "NSK-04",
        "title": "Cast Bell-Metal Vats at Seventy-Eight Copper to Twenty-Two Tin with Four Lug Ears, the Bamboo-Hafted Perforated Scum Ladle & the Beeswax-Dressed Bevelled Rubbing Paddle",
        "query": "Which hard plant of a Mohanur rubbing shed is bought in from four other crafts and is marked off from a block-jaggery yard by containing no casting moulds at all, including heavy cast bell-metal bronze finishing vats of roughly seventy-eight parts copper to twenty-two parts tin, one and a half to two and a quarter metres across the mouth and forty to sixty millimetres thick at the base with a rolled thickened rim and four lug ears for the lifting pole, chosen over thin wrought iron because bronze spreads heat evenly and will not pit and blacken the amber grain with iron tannate so that the izhuppu and urasal vats are always bronze, a hammered bronze perforated scum ladle of three hundred millimetres pierced with six-to-eight-millimetre holes on a two-metre bamboo-sheathed haft worked with a flat-bladed raft-herding spatula, and the signature sugar-aerating scraping paddle of portia or tamarind hardwood about three hundred and fifty by sixty millimetres bevelled to a chisel edge on the leading face, hafted long enough for two men to stand off the hot granite trough, dressed with beeswax and never oiled?",
        "expected_slugs": [
            "artifact-heavy-cast-iron-and-bronze-boiling-vats-and-wooden-aerating-paddles"
        ]
    },
    {
        "id": "NSK-05",
        "title": "Supersaturation Coefficient 1.15 to 1.25, the Duhring-Line Boiling-Point Elevation, Shear-Induced Secondary Nucleation & Invert Sugar as a Low-Glass-Transition Lubricant Film",
        "query": "Why does a rubbed strike yield loose grain where an undisturbed strike yields one block, as a question of supersaturation kinetics and shear rather than recipe, where boiling carries the syrup across the metastable zone to a supersaturation coefficient near one point one five to one point two five at which sucrose grows on an existing face but will not nucleate spontaneously and the eight-to-twelve-degree boiling-point elevation above water is in effect a Duhring-line reading of that concentration, where a mass left alone passes into labile supersaturation and nucleates everywhere at once so interlocking dendrites cement into a single slab, where the paddle stroke abrades fines off formed grains to give shear-induced secondary nucleation at a controlled rate and keeps breaking growing crystals apart into independent polycrystalline agglomerates, and where glucose and fructose at eight to twelve percent raise mother-liquor viscosity, slow sucrose diffusion to the crystal face, raise total solubility and above all remain a non-crystallising amorphous film of low glass transition round every grain that prevents fusion, so that with no centrifuge to strip it Ostwald ripening and caking are held off only by drying to two or three percent moisture?",
        "expected_slugs": [
            "concept-sucrose-crystallization-kinetics-reducing-sugars-and-non-centrifugal-granulation"
        ]
    },
    {
        "id": "NSK-06",
        "title": "Flood-Recession Vandal Loam over Channel Sand at lat 11.0500 lng 78.1400, a Perched Water Table Two to Four Metres Down & Thai Cold-Spell Ripening to Eighteen-to-Twenty-One Brix",
        "query": "What material terroir settled a country-sugar belt at latitude 11.0500 north and longitude 78.1400 east on the middle Cauvery, where the river has cut through the Peninsular Gneissic Complex and laid down a deep stratified vandal loam of fine mica-bearing silt over coarse channel sand so that each flood recession sheets fresh silt across the first terrace and the cane ground is manured by hydrology rather than by cartage while the sand bed below drains freely enough that twelve-month cane never waterlogs at the root crown, where a perched water table standing two to four metres down with its capillary fringe reaching the rooting zone carries the crop between anicut-fed channel turns and the loam's high base saturation at pH seven point four to eight point two with good exchangeable potassium favours sucrose storage over vegetative bulk, and where cane standing through the dry Thai cold nights undergoes the sucrose-accumulating arrest that lifts juice from fourteen-to-sixteen degrees Brix to eighteen-to-twenty-one at harvest with a purity coefficient of eighty-two to eighty-six and an internode Brix gradient the cutter reads by thumbnail, so that thick-rinded nattu karumbu of the Saccharum barberi and sinense lineages is grown because it mills on granite rollers without shattering?",
        "expected_slugs": [
            "concept-mohanur-cauvery-riverine-alluvium-and-high-sucrose-riparian-sugarcane-terroir"
        ]
    },
    {
        "id": "NSK-07",
        "title": "Aalai Thirappu Mill-Opening Offerings, Shed Purity Rules Barring Salt Tamarind and Curd, Shares Measured in Paanai of Juice & the Strike-Night Nurukku Feast",
        "query": "What body of custom tells the cutter, the mill hand and the boiling master of the Mohanur reach what may be done and when, where the season opens with the aalai thirappu mill-opening day as the first cut bundle is stood upright at the field edge, a pair of whole canes is tied at the house doorpost for Thai Pongal and offered with the first juice to Pillaiyar and the very first ladle of syrup is poured back onto the hearth mouth before anyone tastes it, where the shed keeps purity rules that are chemistry wearing ritual dress so that no salt, no tamarind and no curd may come near the open pans and footwear stops at the trough line because a trace of acid or chloride will invert a strike and a smear of fat will kill the rubbing, where labour custom pays the crushing team in juice measured by the paanai, gives the boiling master his share in the first fine grade, lets the cutter's children claim the sweet cane tops and the mill bullocks take the rest as fodder while the aalai paattu work song is pitched to the bullock's round so sweep tempo and song are one clock, and where the night of the strike is itself a feast of hot nurukku crumble eaten off the paddle and thin paagu sipped from the cooling pan?",
        "expected_slugs": [
            "concept-sangam-curing-canons-of-karumbu-pagu-confections-and-agronomic-feasts"
        ]
    },
    {
        "id": "NSK-08",
        "title": "Mohanur at lat 11.0500 lng 78.1400: The Riverfront Sand Terrace of Upright Roller Beds and Lime-Rendered Juice Channels, Granite Rubbing Troughs and the Commission Mandi",
        "query": "Which marutham riverfront settlement at latitude 11.0500 north and longitude 78.1400 east on the middle Cauvery at the eastern march of ancient Kongu-Nadu is taken not as a jaggery-casting village but as the hereditary seat of loose non-centrifugal country brown sugar made by rubbing and never by moulding, its working ground the riverfront sand terrace where upright charnockite roller mills stand in sunken stone beds under thatched sheds with their bullock sweeps circling and lime-rendered juice channels run from the mill bed down to the settling tanks, its one defining installation the shallow granite rubbing troughs behind the four-pan boiling lines set in clay-luted tunnel flues fired on their own bagasse where two hands work hardwood paddles in a figure-of-eight stroke, its raw material the twelve-month thick-rinded nattu karumbu of the flood-recession vandal loam on the first terrace cut in the dry Thai cold spell at eighteen to twenty-one degrees Brix and milled within two hours, its vats bought from bell-metal founders and its paddles from portia and tamarind carvers, and its market the riverfront commission mandi weighing amber grain by the brass padi and the twenty-padi marakkal and sending it by cart on the Namakkal and Karur roads?",
        "expected_slugs": [
            "place-mohanur-ancient-kongunadu-sugarcane-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Country Brown Sugar Nattu Sarkarai & Sugarcane Mill Hydraulics")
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
