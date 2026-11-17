#!/usr/bin/env python3
"""
Benchmark: Batch 65 Corpus 1 - Ancient Tamil Pearl Fishery & Underwater Chank Diving (MUT-01..08)
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "MUT-01",
        "title": "Gulf of Mannar Pearl Oyster Bank Free-Diving Technology",
        "query": "How did ancient Tamil pearl divers plunge 10 to 20 fathoms into the submarine paaru banks of the Gulf of Mannar using granite foot-sinkers to harvest Pinctada radiata oysters?",
        "expected_slugs": ["technology-gulf-of-mannar-pearl-oyster-bank-free-diving-technology"]
    },
    {
        "id": "MUT-02",
        "title": "Granite Sinking Stone & Tortoise-Shell Diving Implements",
        "query": "What were the design features of the 15-20 kg granite amukku-kal sinking stone, horn spring nose-clips, and tortoise-shell water goggles used in Korkai pearl diving?",
        "expected_slugs": ["artifact-granite-sinking-stone-and-tortoise-shell-diving-goggles"]
    },
    {
        "id": "MUT-03",
        "title": "Shark-Charmer (Kadal-Katti) Oceanic Warding Mechanics",
        "query": "How did the Kadal-Katti shark charmer protect pearl divers in the Gulf of Mannar through acoustic concussion rhythms of sekkandi bronze gongs, pungent Holigarna herbal repellent oils, and ocean warding incantations?",
        "expected_slugs": [
            "concept-shark-charmer-kadal-katti-mantric-warding-mechanics",
            "concept-kadal-kattu-shark-protective-mantras-and-padi-safety-protocols"
        ]
    },
    {
        "id": "MUT-04",
        "title": "Nested Copper Perforated Pearl Grading Sieves (Soravu & Salli)",
        "query": "How did Korkai pearl sorters use graduated copper sieves like soravu and salli with hundreds of apertures to classify pearls into eleven grades from chooranam to seed pearls?",
        "expected_slugs": ["artifact-nested-copper-perforated-pearl-grading-sieves"]
    },
    {
        "id": "MUT-05",
        "title": "Ancient Korkai Pandya Royal Pearl Fishery Guild",
        "query": "How did the Pandya royal pearl fishery guild at Korkai manage fleet licensing, royal one-third levies arasa-pangu, and pearl auctions for Mediterranean and Arabian traders?",
        "expected_slugs": ["institution-ancient-korkai-pandya-royal-pearl-fishery-guild"]
    },
    {
        "id": "MUT-06",
        "title": "Ancient Korkai Pandya Pearl Fishery Haven",
        "query": "What archaeological evidence of oyster decomposing yards, chank debitage mounds, and Roman amphorae confirms Korkai port on the Tamirabarani as the ancient pearl capital?",
        "expected_slugs": ["place-korkai-ancient-pandya-pearl-fishery-haven"]
    },
    {
        "id": "MUT-07",
        "title": "Maduraikkanji & Periplus Korkai Pearl Mart Accounts",
        "query": "How do Sangam verses in Maduraikkanji by Mankudi Maruthanar and the Greek Periplus of the Erythraean Sea both document the Korkai pearl mart and Roman gold drain?",
        "expected_slugs": ["text-maduraikkanji-and-periplus-korkai-pearl-mart-accounts"]
    },
    {
        "id": "MUT-08",
        "title": "Sacred Dextral Valampuri Chank Diving & Conch Cutting",
        "query": "Traditional harvesting of marine conch shells Turbinella pyrum alongside pearl oysters in the Palk Bay and Gulf of Mannar revering ultra-rare clockwise dextral shells valampuri sangu and cutting",
        "expected_slugs": [
            "concept-sacred-dextral-valampuri-chank-diving-and-conch-cutting",
            "concept-sacred-turbinella-pyrum-chank-sawing-and-bangle-lapidary"
        ]
    }
]

def get_embedding(text):
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=== Running Benchmark: Ancient Tamil Pearl Fishery ===")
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
