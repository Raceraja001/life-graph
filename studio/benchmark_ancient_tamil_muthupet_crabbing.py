#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Muthupet Mangrove Estuarine Mud Crab (Nandu) Bamboo Wicker Trap
(Nandu Koodu) Weaving, Staking & Tidal Creek Ecology
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "MTP-01",
        "title": "Split-Bamboo Slat Steeping & Inverted-Funnel Crab Pot Weaving",
        "query": "How is a Muthupet nandu koodu bamboo crab trap made: thorny bamboo culms split with a billhook into outer-skin slats and thin weavers, steeped for weeks in pond water to leach starch against powder-post beetles and smoked over the hearth, ribs paired-twined into a barrel or flat box pot with 2-3 cm mesh, and an inward-pointing funnel tapering to a narrow throat of sharpened slat tips raised above the floor?",
        "expected_slugs": ["technology-split-bamboo-slat-steeping-and-inverted-funnel-crab-pot-weaving"],
    },
    {
        "id": "MTP-02",
        "title": "Intertidal Mudflat Staking, Nocturnal Ebb-Tide Hauling & Claw Binding",
        "query": "How do Muthupet crabbers fish for Scylla mud crabs through a tide: setting baited pots on creek margins with funnels across the current tied to stakes driven into the mud, wading out on the dark-night ebb around amavasai to haul and re-bait them, probing burrows with an iron hook, and binding the claws of live crabs with palmyra leaf strips to keep them alive for export?",
        "expected_slugs": ["technology-intertidal-mudflat-staking-nocturnal-ebb-tide-hauling-and-claw-binding"],
    },
    {
        "id": "MTP-03",
        "title": "Woven Bamboo Nandu Koodu Crab Pots & Palm-Leaf Tie Cords",
        "query": "What forms and parts does the finished Muthupet bamboo crab pot have, urulai koodu barrel, thattai koodu box with two funnels, kumbal koodu and lidded holding basket, with ribs, hoops, bait pocket, ballast stone, toggle lid and owner's marker, and what cords of palmyra leaf strip, twisted panai naar stalk fibre and coconut coir tie it, and how long does a pot last?",
        "expected_slugs": ["artifact-woven-bamboo-nandu-koodu-crab-pots-and-palm-leaf-tie-cords"],
    },
    {
        "id": "MTP-04",
        "title": "Mangrove Stilt-Root Stakes, Iron Probing Rods & Woven Creels",
        "query": "What tools does a lagoon crabber carry besides the pots: pointed anchoring stakes once cut from Rhizophora prop roots and now from casuarina because mangrove cutting is banned, the blacksmith-forged iron hook rod nandu kambi for pulling crabs out of burrows, narrow-mouthed bamboo creels and holding cages, and earthen bait pots for fermenting trash fish?",
        "expected_slugs": ["artifact-mangrove-stilt-root-stakes-iron-probing-rods-and-woven-creels"],
    },
    {
        "id": "MTP-05",
        "title": "Crustacean Chemosensory Foraging & Non-Return Funnel Geometry Hydrodynamics",
        "query": "Why do mud crabs enter a baited trap and fail to escape: how do aesthetasc hairs on flicking antennules and dactyl chemoreceptors detect amino acids, betaine and AMP from fermented bait, how do crabs track a turbulent odour plume upstream by rheotaxis, and how do a raised narrow throat and inward slat tips make the funnel a one-way valve?",
        "expected_slugs": ["concept-crustacean-chemosensory-foraging-and-non-return-funnel-geometry-hydrodynamics"],
    },
    {
        "id": "MTP-06",
        "title": "Muthupet: Ancient Cholanadu Mangrove Haven of the Pamaniyar Estuary",
        "query": "Which town at lat 10.4000 lng 79.5100 in Thiruvarur district, at the tail of the Kaveri delta where the Pamaniyar and Koraiyar enter a mangrove lagoon of the Great Vedaranyam Swamp, between Thiruthuraipoondi, Adirampattinam and Vedaranyam, with a famous dargah and Marakkayar traders, was hit by Cyclone Gaja in 2018 and lives by mud crabbing?",
        "expected_slugs": ["place-muthupet-ancient-cholanadu-mangrove-haven"],
    },
    {
        "id": "MTP-07",
        "title": "Muthupet Traditional Estuarine Crab-Catchers' Guilds & Lagoon Seafood Mandis",
        "query": "How is the Muthupet mud crab trade organised: customary family rights to creek stretches settled by village panchayats, commission agents advancing tied credit and grading crabs, landing centres at Adirampattinam and Kodiakkarai, live-crab export to Singapore and Malaysia under MPEDA rules, crab fattening, the RGCA hatchery at Thoduvai, and Joint Mangrove Management committees?",
        "expected_slugs": ["institution-muthupet-traditional-estuarine-crab-catchers-guilds-and-lagoon-seafood-mandis"],
    },
    {
        "id": "MTP-08",
        "title": "Sangam Kurunthokai & Ainkurunuru Verses on Estuarine Crabs and Mangrove Creeks",
        "query": "Which classical Tamil anthologies mention crabs, and what do they say: Kurunthokai Neithal poems with alavan shore crabs, herons and kazhi backwaters, the witness motif of Kurunthokai 25, the Kalavan pattu of Orampokiyar's Marutham hundred in Ainkurunuru, Ammuvanar's Neithal hundred, and what these texts fail to say about crab pots or Muthupet?",
        "expected_slugs": ["text-sangam-kurunthokai-and-ainkurunuru-verses-on-estuarine-red-crabs-and-mangrove-creeks"],
    },
]


def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]


def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Muthupet Mud Crab (Nandu Koodu) Bamboo Trap Weaving, Staking & Tidal Creek Ecology")
    print(f"Model: {MODEL_NAME} | Dimension: 1024 | Total Queries: {len(BENCHMARK_QUERIES)}")
    print("=" * 80)

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    passed = 0
    total = len(BENCHMARK_QUERIES)

    for item in BENCHMARK_QUERIES:
        qid = item["id"]
        expected = item["expected_slugs"]

        q_emb = get_embedding(item["query"])
        cur.execute("""
            SELECT node_slug, 1 - (embedding <=> %s::vector) AS sim
            FROM rag_chunks
            ORDER BY embedding <=> %s::vector
            LIMIT 5;
        """, (q_emb, q_emb))
        rows = cur.fetchall()

        top_match = rows[0][0] if rows else "NONE"
        top_sim = rows[0][1] if rows else 0.0

        matched = False
        for rank, (r_slug, _) in enumerate(rows):
            if r_slug in expected:
                matched = True
                status = "PASS" if rank == 0 else f"RANK-{rank+1}"
                print(f"[{qid}] {status} | Top: {top_match} ({top_sim:.4f}) | Expected: {expected}")
                if rank == 0:
                    passed += 1
                break
        if not matched:
            print(f"[{qid}] FAIL | Top: {top_match} ({top_sim:.4f}) | Expected: {expected}")

    cur.close()
    conn.close()

    print("=" * 80)
    acc = (passed / total) * 100
    print(f"Results: {passed}/{total} passed Top-1 ({acc:.1f}%)")
    print("=" * 80)
    if acc < 100.0:
        sys.exit(1)


if __name__ == "__main__":
    main()
