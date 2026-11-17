#!/usr/bin/env python3
"""
Benchmark for Batch 64 Corpus 3:
Ancient Tamil Salt Harvesting & Marine Evaporation Pans (UPP-01..08)
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "UPP-01",
        "title": "Tiered Tidal Estuary Brine Concentration & Evaporation Pans",
        "query": "How did ancient coastal saltworks uppalam channel estuarine seawater through sluice gates into tiered kondam reservoirs and clay-lined paththi pans for solar salt harvesting?",
        "expected_slugs": ["technology-tiered-tidal-estuary-brine-concentration-and-evaporation-pans"]
    },
    {
        "id": "UPP-02",
        "title": "Curved Wooden Salt Skimming Rake (Uppu-Vaari) & Wicker Baskets",
        "query": "Describe the traditional salt harvesting implements including the curved wooden skimmer rake uppu-vaari and woven palmyra wicker drainage baskets.",
        "expected_slugs": ["artifact-curved-wooden-salt-skimming-rake-uppu-vaari-and-wicker-baskets"]
    },
    {
        "id": "UPP-03",
        "title": "Solar Halite Crystallization & Mother-Liquor Drainage Dynamics",
        "query": "What are the thermodynamics of solar evaporation where pure sodium chloride halite crystallizes between 25 and 28 Baume while bitter magnesium mother liquor kasugu is drained away?",
        "expected_slugs": ["concept-solar-halite-crystallization-and-mother-liquor-drainage-dynamics"]
    },
    {
        "id": "UPP-04",
        "title": "Heavy-Wheeled Umanar Bullock Cart & Tarred Salt Transport Sacks",
        "query": "How were heavy wooden bullock carts with iron tires and resin-tarred waterproof sacks engineered for long-distance salt transport by the Umanar across sandy terrain?",
        "expected_slugs": ["artifact-heavy-wheeled-umanar-bullock-cart-and-tarred-salt-transport-sacks"]
    },
    {
        "id": "UPP-05",
        "title": "Ancient Sangam Umanar Salt Merchant Guild & Caravan Network",
        "query": "What was the social organization of the ancient Sangam Umanar salt merchant guild and their traveling multi-cart caravan expeditions umana-chaathu guarded by armed outriders?",
        "expected_slugs": ["institution-ancient-sangam-umanar-salt-merchant-guild-and-caravan-network"]
    },
    {
        "id": "UPP-06",
        "title": "Ancient Marakkanam (Eyirpattinam) Salt Pan Haven",
        "query": "Where is the ancient maritime salt pan haven of Marakkanam Eyirpattinam located in the Thondaimandalam littoral with coastal lagoons and high solar evaporation?",
        "expected_slugs": ["place-marakkanam-ancient-thondai-salt-pan-haven"]
    },
    {
        "id": "UPP-07",
        "title": "Perumpanarruppadai & Sangam Marine Salt Pan Topographical Poetry",
        "query": "How does Kadiyalur Uruthirankannanar compose Perumpanarruppadai topographical poetry guiding a traveling bard Paanan to Thondaiman Ilanthiraiyan regarding Eyirpattinam salt pan raking?",
        "expected_slugs": ["text-perumpanarruppadai-and-sangam-marine-salt-pan-topographical-poetry"]
    },
    {
        "id": "UPP-08",
        "title": "White Salt for Paddy Barter Economics & Coastal Livelihoods",
        "query": "Explain the ancient Tamil barter parity Nellin ner-kal uppe where white marine salt was exchanged at equal volume parity for unhusked paddy grain between Neithal and Marutham.",
        "expected_slugs": ["concept-white-salt-for-paddy-barter-economics-and-coastal-livelihoods"]
    }
]

def get_embedding(text):
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=== Running Benchmark: Ancient Tamil Salt Harvesting & Marine Evaporation Pans ===")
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

        top_slug, top_sim = rows[0] if rows else (None, 0.0)
        is_hit = top_slug in expected
        status = "PASS" if is_hit else "FAIL"
        if is_hit:
            passed += 1

        print(f"Query [{qid}]: {qtitle}")
        print(f"  Top-1: {top_slug} (sim: {top_sim:.4f}) -> {status}")
        if not is_hit:
            print(f"  Expected: {expected}")
            print("  Top 5 returned:")
            for r in rows:
                print(f"    - {r[0]} (sim: {r[1]:.4f})")
        print("-" * 60)

    cur.close()
    conn.close()

    accuracy = (passed / total) * 100
    print(f"Benchmark Result: {passed}/{total} passed ({accuracy:.1f}% Top-1 Accuracy)")
    if passed == total:
        print("ALL PROBES PASSED!")
        sys.exit(0)
    else:
        print("FAILURES DETECTED!")
        sys.exit(1)

if __name__ == "__main__":
    main()
