#!/usr/bin/env python3
"""
Benchmark: Batch 65 Corpus 3 - Ancient Tamil Hydraulic Water Lifting & Swing-Basket Wells (KAV-01..08)
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "KAV-01",
        "title": "Counterpoised Lever Sweep (Ettram) Hydraulic Picottah",
        "query": "How does the ancient Tamil counterpoised lever sweep ettram picottah utilize a palmyra log beam balanced against a granite counterweight stone etti-kal to lift water?",
        "expected_slugs": ["technology-counterpoised-lever-sweep-ettram-hydraulic-picottah"]
    },
    {
        "id": "KAV-02",
        "title": "Bullock-Drawn Stitched Leather (Kavalai) Water Bucket",
        "query": "What are the mechanical components of the 200-liter stitched ox-hide kavalai thombai bucket with its flexible discharge snout vaal and dual ropes for deep well irrigation?",
        "expected_slugs": ["artifact-bullock-drawn-stitched-leather-kavalai-water-bucket"]
    },
    {
        "id": "KAV-03",
        "title": "Kavalai-Medu Inclined Draft Ramp Gravity Mechanics",
        "query": "How does the earthen inclined ramp kavalai medu leverage the descending body weight of a pair of draft bullocks to counteract the gravitational load of the leather bucket?",
        "expected_slugs": ["concept-kavalai-medu-inclined-draft-ramp-gravity-mechanics"]
    },
    {
        "id": "KAV-04",
        "title": "Wicker Swing-Basket (Irattikkai) Irrigation Scoop",
        "query": "How do two facing farmers operate the woven wicker swing-basket irattikkai or sevai koodai using four cords to scoop water from ditches into higher field channels?",
        "expected_slugs": ["artifact-wicker-swing-basket-irattikkai-irrigation-scoop"]
    },
    {
        "id": "KAV-05",
        "title": "Ancient Kongu Chera Irrigation Well Commons Guild",
        "query": "How did the Chera period Neer-Kavalar and agrarian well commons councils in the Amaravathi basin manage rotational drawing rights murai paathi and well maintenance?",
        "expected_slugs": ["institution-ancient-kongu-chera-irrigation-well-commons-guild"]
    },
    {
        "id": "KAV-06",
        "title": "Ancient Karur Chera Hydraulic Picottah Haven",
        "query": "Historic royal inland capital Vanji Karuvur of the Sangam Cheras along Amaravathi River famed for bedrock step-well networks chiseled fulcrum stone uprights ettrak-kal and urai-kinaru well haven",
        "expected_slugs": ["place-karur-ancient-chera-hydraulic-picottah-haven"]
    },
    {
        "id": "KAV-07",
        "title": "Purananuru & Sirupanatruppadai Hydraulic Irrigation Hymns",
        "query": "How do Sangam poems in Purananuru 18 by Kudapulavanar and Sirupanatruppadai depict well water-lifting devices and the creaking sounds of garden picottahs?",
        "expected_slugs": ["text-purananuru-and-sirupanatruppadai-hydraulic-irrigation-hymns"]
    },
    {
        "id": "KAV-08",
        "title": "Gravity-Fed Stone Flume (Salam) Field Distribution Hydrology",
        "query": "How does the granite cistern salam still gushing well water and feed gently graded masonry kannaru flumes and madai sluices to irrigate paddy fields without erosion?",
        "expected_slugs": ["concept-gravity-fed-stone-flume-salam-field-distribution-hydrology"]
    }
]

def get_embedding(text):
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=== Running Benchmark: Ancient Tamil Hydraulic Water Lifting ===")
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
