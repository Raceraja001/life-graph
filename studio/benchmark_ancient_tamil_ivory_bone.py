#!/usr/bin/env python3
"""
Benchmark: Batch 59 - Keezhadi Ancient Ivory Lathe-Turning, Relief Carving & Sangam Bone Projectile Technology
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
    "id": "IVB-01",
    "title": "Reciprocating bow-lathe ivory turning and hatching",
    "query": "How was ivory turned on a reciprocating bow-lathe (vil-kadaisal) whose cord wraps the mandrel so the graver cuts only on the forward half-cycle, then relief-carved by ground-lowering and finished with cross-hatching lines 0.3-0.8 mm apart?",
    "expected_slugs": [
      "technology-ancient-tamil-ivory-lathe-turning-relief-carving-and-hatching-technology"
    ]
  },
  {
    "id": "IVB-02",
    "title": "Bone arrowhead groove-and-splinter, tang/socket and fire-hardening",
    "query": "How were bone and antler arrowheads made by groove-and-splinter extraction from metapodials, sandstone abrasion to a lenticular section, tapering tang or bored conical socket, and fire-hardening in hot ash below 300 C?",
    "expected_slugs": [
      "technology-bone-and-antler-arrowhead-point-sawing-abrasion-and-fire-hardening-technology"
    ]
  },
  {
    "id": "IVB-03",
    "title": "Schreger angles and dentine crystallography",
    "query": "How do sinusoidal dentinal tubules create the Schreger pattern in elephant ivory, with outer Schreger angles above 115 degrees versus mammoth below 90, in a carbonated hydroxyapatite and type-I collagen composite?",
    "expected_slugs": [
      "concept-elephant-dentine-ivory-schreger-line-crystallography-and-carving-mechanics"
    ]
  },
  {
    "id": "IVB-04",
    "title": "Kaanavar tusk gathering and hill-to-plain barter",
    "query": "How did Kaanavar and Kuravar hill tribes gather tusks from naturally dead elephants, pit-traps and tiger kills and barter them with honey and pepper at foothill exchange points, while Velir chieftains claimed wild tusks as tribute?",
    "expected_slugs": [
      "concept-sangam-hunting-ecology-elephant-tusk-gathering-and-forest-tribal-trade"
    ]
  },
  {
    "id": "IVB-05",
    "title": "Bone point fracture toughness and impact microwear",
    "query": "What is the fracture toughness of cortical bone versus flint, and how do spin-off fractures, tip crushing, tang splitting and SEM microwear separate bone projectile points from awls and styluses in composite arrows?",
    "expected_slugs": [
      "concept-bone-point-fracture-mechanics-composite-projectile-design-and-microwear"
    ]
  },
  {
    "id": "IVB-06",
    "title": "Keezhadi ivory dice, double-sided combs and ear studs",
    "query": "Describe the Keezhadi ivory dice (pakadai) with incised dot-in-circle concentric ring numerals, double-sided ivory combs with cross-hatched central bars, lathe-turned ivory hairpins and grooved ivory ear studs.",
    "expected_slugs": [
      "artifact-keezhadi-carved-ivory-dice-combs-hairpins-and-ear-ornaments"
    ]
  },
  {
    "id": "IVB-07",
    "title": "Keezhadi Pallichandai Thidal ivory and bone craft haven",
    "query": "Keezhadi Pallichandai Thidal on the Vaigai south-east of Madurai as an early Pandya ivory and bone craft centre with antler offcuts, polished bone points and tusks from the Varusanadu and Palani hills.",
    "expected_slugs": [
      "place-keezhadi-ancient-pandya-ivory-and-bone-craft-haven"
    ]
  },
  {
    "id": "IVB-08",
    "title": "Malaipadukadam guide-poem to Nannan and Akananooru tuskers",
    "query": "How do Akananooru kurinji poems of tuskers raiding millet fields and paran platform watchmen, and the Malaipadukadam guide-poem leading bards to Nannan of Pal Kunrakkottam, describe ivory and hunting?",
    "expected_slugs": [
      "text-sangam-akananooru-and-malaipadukadam-descriptions-of-ivory-and-hunting"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 59 - Keezhadi Ancient Ivory Lathe-Turning, Relief Carving & Sangam Bone Projectile Technology")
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
