#!/usr/bin/env python3
"""
Benchmark: Batch 63 - Ancient Tamil Madurai Jasmine Floriculture (MAL-01..08)
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
  {
    "id": "MAL-01",
    "title": "Pre-dawn bud harvest, mottu stage and plantain fiber vascular hydration",
    "query": "How does pre-dawn harvesting of Jasminum sambac buds before sunrise, followed by knotting with fresh plantain pseudostem fiber vazhai naar, preserve petiole vascular hydration and prevent petal wilting?",
    "expected_slugs": [
      "technology-dawn-bud-harvesting-and-plantain-fiber-knotting-vascular-hydration-technology"
    ]
  },
  {
    "id": "MAL-02",
    "title": "Cold sesame oil enfleurage, thailam oorudhal and volatile monoterpene saturation",
    "query": "How does traditional cold sesame oil enfleurage extract delicate jasmine scent compounds like benzyl acetate and linalool without heat degradation to produce vasana thailam?",
    "expected_slugs": [
      "technology-cold-sesame-enfleurage-and-vasana-thailam-jasmine-volatile-extraction-technology"
    ]
  },
  {
    "id": "MAL-03",
    "title": "Vazhai-naar bast peeling, brass poo koodai and ventilated bamboo thattoor trays",
    "query": "What is the role of vazhai naar plantain bast fibers, perforated brass poo koodai collection baskets, and ventilated bamboo thattoor trays in Tamil jasmine garland knotting?",
    "expected_slugs": [
      "artifact-vazhai-naar-plantain-bast-fibers-brass-poo-koodai-and-bamboo-drying-thattoor"
    ]
  },
  {
    "id": "MAL-04",
    "title": "Glazed bharani earthenware jars, tinned copper kinnam and oil perfume flasks",
    "query": "What are the lidded copper thailam kinnam oil pots and glazed earthenware enfleurage urns used to steep aromatic jasmine blossoms in cold sesame oil?",
    "expected_slugs": [
      "artifact-copper-thailam-kinnam-and-glazed-terracotta-enfleurage-fragrance-vessels"
    ]
  },
  {
    "id": "MAL-05",
    "title": "Nocturnal anthesis, benzyl acetate, linalool and indole volatile burst kinetics",
    "query": "Explain the nocturnal anthesis volatile burst in Jasminum sambac, releasing benzyl acetate, linalool, indole, and methyl anthranilate during petal opening.",
    "expected_slugs": [
      "concept-jasminum-sambac-benzyl-acetate-terpenoid-volatilization-and-bud-opening-kinetics"
    ]
  },
  {
    "id": "MAL-06",
    "title": "Musa pseudostem microfibrillar channels and petiole turgor preservation mechanics",
    "query": "Why does plantain pseudostem bast fiber provide superior capillary water retention and turgor maintenance for knotted jasmine flower petioles compared to cotton thread?",
    "expected_slugs": [
      "concept-bast-fiber-capillary-water-retention-and-petiole-turgor-preservation-mechanics"
    ]
  },
  {
    "id": "MAL-07",
    "title": "Allangadi evening bazaars, poo-vanigam and fragrant kanni hair adornment",
    "query": "What was the cultural aesthetics and commerce of evening jasmine flower adornment and poo vanigam across Sangam marutham urban centers?",
    "expected_slugs": [
      "concept-sangam-marutham-poo-vanigam-and-evening-malligai-adornment-aesthetics"
    ]
  },
  {
    "id": "MAL-08",
    "title": "Madurai Meenakshi sacred nandavanam, Poo-Kaikolar guilds and thiruppalli-thaamam",
    "query": "How did the royal Madurai Meenakshi Amman temple nandavanam sacred groves and Poo-Kaikolar garland weaving guilds manage daily ritual flower endowments?",
    "expected_slugs": [
      "institution-madurai-meenakshi-temple-nandavanam-garland-guilds-and-poo-kaikolar-endowments"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 63 - Ancient Tamil Madurai Jasmine Floriculture (MAL-01..08)")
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
