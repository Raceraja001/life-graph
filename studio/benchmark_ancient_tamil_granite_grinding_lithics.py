#!/usr/bin/env python3
"""
Benchmark: Batch 63 - Ancient Tamil Domestic Granite Grinding Lithics (AMM-01..08)
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
  {
    "id": "AMM-01",
    "title": "Charnockite boulder selection, concave basin hollowing and conical kuzhavi dressing",
    "query": "How did Tamil stone masons hollow out monolithic charnockite boulders into hemispherical wet-grinding mortars aattukal paired with conical pestles kuzhavi?",
    "expected_slugs": [
      "technology-monolithic-charnockite-aattukal-hollowing-and-conical-kuzhavi-dressing-technology"
    ]
  },
  {
    "id": "AMM-02",
    "title": "Kal-kothuvor chisel pecking, micro-conchoidal cavities and asperity regeneration",
    "query": "Explain the traditional kal-kothudhal stone pecking technique using hardened steel point chisels to re-roughen polished granite surfaces and regenerate cutting asperities.",
    "expected_slugs": [
      "technology-kal-kothudhal-fine-point-chisel-pecking-and-shear-asperity-regeneration-technology"
    ]
  },
  {
    "id": "AMM-03",
    "title": "Rectangular ammi slab, cylindrical rolling kuzhavi and reciprocating paste shearing",
    "query": "Describe the structural features of the flat rectangular granite ammi-kallu curry slab and its matching cylindrical roller stone ammi-kuzhavi.",
    "expected_slugs": [
      "artifact-rectangular-granite-ammi-slab-and-cylindrical-rolling-kuzhavi-crusher"
    ]
  },
  {
    "id": "AMM-04",
    "title": "Two-tier rotary thirugai quern, central pivot pin and grain dehusking clearance",
    "query": "What is the mechanical design of the two-tier rotary granite thirugai quern with central wooden pivot pin and feed hopper used for dehusking millet?",
    "expected_slugs": [
      "artifact-two-tier-rotary-granite-thirugai-quern-and-perforated-central-pivot-post"
    ]
  },
  {
    "id": "AMM-05",
    "title": "Low shear velocity, arabinogalactan air micro-entrainment and viscoelastic batter",
    "query": "How does wet lithic shearing between granite surfaces rupture cellulose cell walls to release bound aromatic oils without friction heat degradation?",
    "expected_slugs": [
      "concept-wet-lithic-shear-viscoelastic-emulsification-and-plant-cell-wall-rupture"
    ]
  },
  {
    "id": "AMM-06",
    "title": "Charnockite quartz-feldspar-hypersthene mosaic and zero grit shedding",
    "query": "Why is Kongu charnockite with interlocking quartz and hypersthene feldspar crystals ideal for resisting abrasive grain wear and preventing grit shedding into food?",
    "expected_slugs": [
      "concept-charnockite-quartz-feldspar-hardness-microtopography-and-abrasion-resistance"
    ]
  },
  {
    "id": "AMM-07",
    "title": "Morning kitchen grinding cadence, ammi-paattu and culinary virundhombal",
    "query": "What was the cultural significance and domestic acoustics of rhythmic morning ammi and aattukal stone grinding in Sangam Mullai households?",
    "expected_slugs": [
      "concept-sangam-domestic-culinary-acoustics-and-mullai-illam-rhythmic-grinding-heritage"
    ]
  },
  {
    "id": "AMM-08",
    "title": "Kongu Kal-Thatchar sculptor guilds, quarry charters and seervarisai dowry stones",
    "query": "How were hereditary stone sculptor guilds Kongu Kal-Thatchar organized to quarry, carve, and distribute domestic culinary lithics and dowry stones?",
    "expected_slugs": [
      "institution-kongu-kal-thatchar-stone-sculptor-guilds-and-domestic-lithic-apprentice-lineages"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 63 - Ancient Tamil Domestic Granite Grinding Lithics (AMM-01..08)")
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
