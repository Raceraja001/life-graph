#!/usr/bin/env python3
"""
Benchmark: Batch 57 - Ancient Tamil Sugarcane (Karumbu) & Jaggery (Vellam) Technology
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
    "id": "KBM-01",
    "title": "Wooden ural-ulakkai mortar-pestle cane crusher with eruthu-kol sweep beam",
    "query": "How did the Tamil ural-ulakkai wooden mortar-pestle aalai with a gyratory pestle-roller and bullock eruthu-kol sweep beam crush cane billets, drain juice to a buried sump pot, and re-press bagasse by primitive imbibition for 45 to 60 percent extraction?",
    "expected_slugs": [
      "technology-karumbu-wooden-mortar-roller-crushing-and-juice-extraction-technology"
    ]
  },
  {
    "id": "KBM-02",
    "title": "Three-pan muthal-idai-kadai kopparai cascade and achu mold casting",
    "query": "How is vellam made with milk-of-lime sunnambu-neer clarification, vendai mucilage azhukku scum flotation, the three-pan muthal, idai and kadai kopparai cascade, striking paagu at 118 degrees by the cold-water thread test, and casting into achu molds?",
    "expected_slugs": [
      "technology-vellam-alkaline-lime-clarification-multi-stage-pan-boiling-and-mold-casting-technology"
    ]
  },
  {
    "id": "KBM-03",
    "title": "Maillard Amadori, Strecker, HMF and sucrose to reducing-sugar ratio in jaggery",
    "query": "Explain jaggery biochemistry: invertase and acid-catalysed sucrose inversion, Maillard N-glycosylamine Amadori rearrangement and Strecker degradation to melanoidins, HMF caramelization, and the sucrose to reducing-sugar ratio that sets vellam hard.",
    "expected_slugs": [
      "concept-sucrose-crystallization-inversion-prevention-and-jaggery-caramelization-biochemistry"
    ]
  },
  {
    "id": "KBM-04",
    "title": "Adhigaman cane introduction and Sangam riparian paaththi irrigation agroforestry",
    "query": "How did Sangam marutham farmers grow the noble cane brought by Adhigaman's ancestors using karanai setts, ratoon stubble, paaththi ridge-and-furrow beds, eri thoombu sluices, erram well-sweeps and kamalai buckets in a cane-paddy-banana agroforestry mosaic?",
    "expected_slugs": [
      "concept-sangam-karumbu-agroforestry-adhigaman-ancestral-introduction-and-riparian-irrigation"
    ]
  },
  {
    "id": "KBM-05",
    "title": "Siddha jaggery anupanam, Thirikadugu respiratory toning and iron haematinic",
    "query": "In Siddha Gunapadam, why is jaggery used as anupanam with Thirikadugu for kabam cough and iraippu, to clear inhaled dust by mucociliary clearance, and as a non-heme iron haematinic for paandu anaemia?",
    "expected_slugs": [
      "concept-siddha-vellam-jaggery-pharmacology-respiratory-toning-and-iron-bioavailability"
    ]
  },
  {
    "id": "KBM-06",
    "title": "Ochre-burnished bharani syrup jars, kanna-agappai skimmers and moongil kottai baskets",
    "query": "What were the red-ochre burnished earthenware bharani jars for karumbu-paagu syrup and kaakkai-paagu treacle, the perforated kanna-agappai skimming ladles on bamboo handles, and the plantain-sheath lined moongil kottai baskets for jaggery balls?",
    "expected_slugs": [
      "artifact-earthenware-syrup-storage-bharani-wooden-skimming-ladles-and-bamboo-sugar-baskets"
    ]
  },
  {
    "id": "KBM-07",
    "title": "Mohanur Kongu jaggery belt of Paramathi-Velur, Pothanur and Kabilarmalai",
    "query": "Which Namakkal town on the north bank of the Kaveri at the edge of Kongu Nadu anchors the urundai-vellam jaggery belt of Paramathi-Velur, Pothanur, Jedarpalayam, Kabilarmalai and Pandamangalam?",
    "expected_slugs": [
      "place-mohanur-ancient-kongu-karumbu-sugarcane-and-vellam-jaggery-haven"
    ]
  },
  {
    "id": "KBM-08",
    "title": "Tharagar commission agents, thundu hand-signal bidding and mandi price rings",
    "query": "How did tharagar commission agents in Kaveri jaggery mandis bind growers through munpanam credit and bid secretly by hand-signals under a thundu towel, forming price-ring cartels later curbed by regulated market committees?",
    "expected_slugs": [
      "institution-kaveri-riparian-sugarcane-planters-guilds-and-jaggery-mandi-cartels"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 57 - Ancient Tamil Sugarcane (Karumbu) & Jaggery (Vellam) Technology")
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
