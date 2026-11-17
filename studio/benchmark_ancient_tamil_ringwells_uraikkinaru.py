#!/usr/bin/env python3
"""
Benchmark: Batch 58 - Terracotta Ring-Wells (Uraikkinaru), Hydraulic Filtration & Urban Drainage Pyrotechnics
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
    "id": "URK-01",
    "title": "Uraikkinaru ring fabrication and undercut stacking",
    "query": "How were uraikkinaru flanged terracotta well rings coil-built on the wheel, paddle-and-anvil beaten, clamp-fired and sunk by undercutting so each flange seats on the ring below?",
    "expected_slugs": [
      "technology-uraikkinaru-wheel-thrown-flanged-terracotta-ring-fabrication-and-stacking-technology"
    ]
  },
  {
    "id": "URK-02",
    "title": "Sand-charcoal-sherd percolation filtration and aquifer recharge",
    "query": "How does multi-stage percolation through pottery sherds, gravel, coarse and fine sand and charcoal filter water and recharge the shallow aquifer, with schmutzdecke and d10 effective size?",
    "expected_slugs": [
      "technology-multi-stage-percolation-sand-charcoal-pottery-sherd-filtration-and-aquifer-recharge-technology"
    ]
  },
  {
    "id": "URK-03",
    "title": "Flange interlocking mechanics and hydrostatic pressure",
    "query": "How does a terracotta ring-well shell resist Rankine lateral earth pressure and subsoil hydrostatic pore-water pressure through hoop compression and flange interlocking?",
    "expected_slugs": [
      "concept-terracotta-flange-interlocking-mechanics-and-subsoil-hydrostatic-pressure-distribution"
    ]
  },
  {
    "id": "URK-04",
    "title": "Keezhadi and Arikamedu soak-pit drainage engineering",
    "query": "What urban hydraulic sanitation did Keezhadi and Arikamedu have, with brick drains, collared terracotta pipe drains, soakage jars and terracotta-ring soak-pits for greywater?",
    "expected_slugs": [
      "concept-sangam-urban-hydraulic-sanitation-keezhadi-and-arikamedu-soak-pit-drainage-engineering"
    ]
  },
  {
    "id": "URK-05",
    "title": "Clay mineralogy, organic temper and leaching resistance",
    "query": "How do kaolinite dehydroxylation to metakaolin, rice-husk organic temper burnout, black core firing and lime spalling decide whether alluvial clay rings resist water leaching?",
    "expected_slugs": [
      "concept-alluvial-clay-mineralogy-organic-temper-pyrotechnics-and-water-leaching-resistance"
    ]
  },
  {
    "id": "URK-06",
    "title": "Heavy potter's wheel, tamping paddles and iron spades",
    "query": "What were the heavy stick-turned kuyavar potter's wheel with flywheel rim and pivot stone, timber thattu-palagai tamping paddles with adaikal anvils, and iron mamatti spades for trench excavation?",
    "expected_slugs": [
      "artifact-heavy-clay-potters-wheel-timber-tamping-paddles-and-trench-excavation-iron-spades"
    ]
  },
  {
    "id": "URK-07",
    "title": "Uraiyur Chola ring-well capital",
    "query": "What did the University of Madras excavations at Uraiyur, the Urandai Chola capital on the Kaveri, reveal about terracotta ring-wells, a dyeing-vat complex and urban drainage?",
    "expected_slugs": [
      "place-uraiyur-ancient-chola-terracotta-ring-well-and-urban-drainage-haven"
    ]
  },
  {
    "id": "URK-08",
    "title": "Kuyavar potter guilds and well-digging assemblies",
    "query": "How did Kuyavar potter guilds and Chola sabha and ur assemblies with the eri-variyam committee commission, endow and maintain public wells and drains?",
    "expected_slugs": [
      "institution-kuyavar-potter-guilds-and-municipal-well-digging-assembly-guilds"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 58 - Terracotta Ring-Wells (Uraikkinaru), Hydraulic Filtration & Urban Drainage Pyrotechnics")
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
