#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Maattu Vandi Cartwrighting, Wheelwright Mechanics & Draft Harnessing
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
        "id": "MVN-01",
        "title": "Vagai Hub, Karuvelam Spokes, Felloe Mortising & Red-Hot Iron Hoop Shrink-Fitting",
        "query": "How does a village cartwright hew a maattu vandi wheel hub or nave (kudam) from dense Albizia procera Vagai timber, adze radiating spokes (aarai) from resilient Acacia nilotica Karuvelam, mortise curved perimeter felloe segments (vatta-palagai) into a polygonal rim, then forge-heat an endless welded iron hoop tire red-hot over burning coconut husk, hammer it onto the wooden wheel and quench it with cold water so the contracting iron shrink-locks the assembly into a pre-stressed monolith?",
        "expected_slugs": [
            "technology-hardwood-spoke-felloe-wheelwrighting-and-iron-tire-shrink-fitting"
        ]
    },
    {
        "id": "MVN-02",
        "title": "Hollowed Nugathadi Over the Hump, Kazhuthani Collar-Ties & Castor-Oil Hub Greasing",
        "query": "Which draught engineering carves a balanced hardwood yoke (nugathadi) hollowed to seat across the muscular shoulder humps of a paired Kangeyam bullock team, lashes leather collar-straps and neck-ties (kazhuthani) with coir so the pull passes through the hump and never the windpipe, mounts a seasoned timber axle-beam (achaani maram) secured by hand-forged hooked iron linchpins (achaani), and packs the hub bore with castor-oil, neem-oil or tallow grease to stop the wood-on-iron bearing charring and seizing under multi-ton haulage?",
        "expected_slugs": [
            "technology-kangeyam-bullock-draft-yoke-harnessing-and-axle-greasing-physics"
        ]
    },
    {
        "id": "MVN-03",
        "title": "Tripartite Plank Wheels, 12-Spoked 1.5-Metre Discs, Glassy Hub Bushings & Teak Thongu-Maram",
        "query": "Which museum assemblage of vehicular running gear comprises solid tripartite dowelled plank wheels and 1.5-metre tall twelve-spoked timber wheels bound in segmented iron strakes, pierced bronze or wrought-iron hub bushings worn glassy and oval by centuries of one-directional rotation, hand-forged ring-headed hooked iron linchpins with leather thong keepers, long curved teakwood draught shafts (thongu-maram), and double-bullock crossbeam yokes with peg sockets and worn coir lashing grooves?",
        "expected_slugs": [
            "artifact-solid-and-spoked-wooden-vandi-wheels-axle-linchpins-and-yokes"
        ]
    },
    {
        "id": "MVN-04",
        "title": "Steam-Bent Bamboo Hoop Vandi Koondu, Palmyra Frond Thatch & Three-Strand Coir Tie-Downs",
        "query": "What cart superstructure steam-bends split river bamboo into identical hoops, ties them into a diagonal barrel-vaulted lattice over the cart bed and thatches the shell with plaited palmyra and coconut fronds or tarred gunny so wedding parties, pilgrims and grain sacks stay dry under tropical sun and torrential monsoon rain, and what high-tensile three-strand twisted coconut coir tie-down ropes, cargo nets and lever-stick twist lashings bind paddy sacks, cotton bales and timber to it?",
        "expected_slugs": [
            "artifact-arched-bamboo-lattice-vandi-canopies-and-coir-freight-ropes"
        ]
    },
    {
        "id": "MVN-05",
        "title": "Centre of Gravity Forward of the Axle, 10-15% Neck Load & Tall-Wheel Rut Bridging",
        "query": "Which applied Newtonian mechanics and tribology of traditional cartwrighting places the centre of gravity slightly forward of the transverse wheel axis so 10 to 15 percent of the vertical payload rests on the bullocks' necks as beneficial yoke weight for hoof traction, minimises ground rolling resistance with tall five-foot wheel diameters that bridge ruts instead of dropping into them on unpaved red mud and sand, and manages boundary friction, bearing pressure and heat in the plain wood-on-metal journal where castor-oil grease separates the sliding surfaces?",
        "expected_slugs": [
            "concept-rotational-friction-bearing-tribology-and-axle-load-distribution"
        ]
    },
    {
        "id": "MVN-06",
        "title": "Palakkad Gap, Rajakesari Peruvazhi & Korangadu-Bred Kangeyam Draft Cattle Terroir",
        "query": "Why did Kongu Nadu become the cart country of South India: the Palakkad Gap as the only major breach in the Western Ghats wall funnelling the Kongu highway called the Rajakesari Peruvazhi through Karur, Dharapuram, Udumalpet, Pollachi and Palakkad, and the semi-arid thorn pastures, korangadu silvipasture grasslands and calcium-rich soils of the Kangeyam tract breeding humped draft bullocks famed for bone density, hard unshod hooves, heat tolerance and stamina that hauled freight caravans of cotton, iron and spices between the Coromandel coast and the Malabar ports?",
        "expected_slugs": [
            "concept-kongunadu-trans-ghats-trade-gap-cart-caravans-and-draft-cattle-terroir"
        ]
    },
    {
        "id": "MVN-07",
        "title": "Saathu Convoys, Padai-Kavalar Escorts, Chathiram Halts & Umanar Salt-for-Paddy Barter",
        "query": "What itinerant Sangam-age cart merchant world moved guild-led convoys called saathu or sartha, scores of bullock carts in column across treacherous arid palai and pastoral mullai highways, hired armed escort warriors (padai-kavalar) against maravar highwaymen of the thorn scrub, halted at endowed wayside rest houses and water-sheds (chathiram, thanneer pandhal, ambalam), camped in ring laagers under banyan trees with hound dogs on the perimeter, and bartered coastal umanar salt for inland paddy, hill pulses, pepper and honey before coinage reached these routes?",
        "expected_slugs": [
            "concept-sangam-highway-freight-logistics-and-itinerant-vandi-saathu-culture"
        ]
    },
    {
        "id": "MVN-08",
        "title": "Pollachi at the Anaimalai Foot and the Eastern Mouth of the Palakkad Corridor",
        "query": "Which thriving market town of Coimbatore district in western Tamil Nadu at lat 10.6600 lng 77.0100, set at the mouth of the Anaimalai hills and the eastern end of the Palakkad trade corridor, is renowned across Tamil history as the cartwrighting capital of Kongu Nadu for its Anaimalai timber seasoning yards, hereditary vandi carpenter streets, bullock cart manufacturing workshops, Kangeyam cattle breeding hinterland, the largest weekly cattle market in southern peninsular India, and its coconut, jaggery and cotton agricultural logistics?",
        "expected_slugs": [
            "place-pollachi-ancient-kongunadu-maattu-vandi-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Maattu Vandi Cartwrighting, Wheelwright Mechanics & Draft Harnessing")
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
