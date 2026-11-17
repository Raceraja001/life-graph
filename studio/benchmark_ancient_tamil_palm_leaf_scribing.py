#!/usr/bin/env python3
"""
Benchmark for Batch 64 Corpus 1:
Ancient Tamil Palm-Leaf Manuscript Scribing & Palmyrography (OLA-01..08)
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "OLA-01",
        "title": "Palm-Leaf Tender Spear Curing & Herbal Desiccation Technology",
        "query": "How did ancient Tamil scribes cure tender apical spear leaves kuruthu olai of Borassus flabellifer by boiling in turmeric and slaked lime chuna neer before polishing with conch shells?",
        "expected_slugs": ["technology-palm-leaf-tender-spear-curing-and-herbal-desiccation-technology"]
    },
    {
        "id": "OLA-02",
        "title": "Tempered Iron Pointed Stylus (Ezhuthani) Engraving Implement",
        "query": "What are the anatomical parts of the traditional Tamil ezhuthani stylus including the fine tempered steel point koormai munai brass grip and top trimming knife vettu kathi?",
        "expected_slugs": ["artifact-tempered-iron-pointed-stylus-ezhuthani-engraving-implement"]
    },
    {
        "id": "OLA-03",
        "title": "Lampblack & Dhavana Oil Incised Groove Inking Mechanics",
        "query": "How is amorphous carbon lampblack kan-mai blended with aromatic dhavana lemongrass essential oil and rubbed into incised palm leaf script grooves to provide contrast?",
        "expected_slugs": ["concept-lampblack-and-dhavana-oil-incised-groove-inking-mechanics"]
    },
    {
        "id": "OLA-04",
        "title": "Perforated Manuscript Leaf Cord Binding & Kaasu Palagai Chassis",
        "query": "Describe the codex architecture of the Tamil palm leaf suwadi with perforated holes strung upon braided cords and clamped between carved teak kaasu palagai end-boards with copper coin toggles.",
        "expected_slugs": ["artifact-perforated-manuscript-leaf-cord-binding-and-kaasu-palagai-chassis"]
    },
    {
        "id": "OLA-05",
        "title": "Ancient Thanjavur Saraswathi Mahal Manuscript Conservancy",
        "query": "What is the historical evolution of the Saraswathi Mahal Library in Thanjavur originating as the Chola Saraswathi Bhandaram and expanded under Serfoji II to preserve palm leaf codices?",
        "expected_slugs": ["institution-ancient-thanjavur-saraswathi-mahal-manuscript-conservancy"]
    },
    {
        "id": "OLA-06",
        "title": "Ancient Thanjavur Saraswathi Mahal Manuscript Haven",
        "query": "Where is the historic royal citadel haven of Thanjavur Saraswathi Mahal located in the Cauvery Delta with vaulted lime chambers for preserving palm leaf manuscripts?",
        "expected_slugs": ["place-thanjavur-ancient-chola-saraswathi-mahal-manuscript-haven"]
    },
    {
        "id": "OLA-07",
        "title": "Tholkaappiyam & Sangam Literary Transmission Scribal Recensions",
        "query": "How were ancient classical texts like Tholkaappiyam and Pathuppattu preserved across two millennia through iterative scribal copying padiyeduthal with colophons and commentaries?",
        "expected_slugs": ["text-tholkaappiyam-and-sangam-literary-transmission-scribal-recensions"]
    },
    {
        "id": "OLA-08",
        "title": "Scribal Orthography & Circular Tamil-Vatteluttu Script Evolution",
        "query": "How did scribal orthography adapt circular Tamil Vatteluttu script morphology omitting the pulli diacritic dot to avoid puncturing cured palm leaf vascular veins?",
        "expected_slugs": ["concept-scribal-orthography-and-circular-tamil-vatteluttu-script-evolution"]
    }
]

def get_embedding(text):
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=== Running Benchmark: Ancient Tamil Palm-Leaf Manuscript Scribing ===")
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
