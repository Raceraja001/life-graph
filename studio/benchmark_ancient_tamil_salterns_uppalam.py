#!/usr/bin/env python3
"""
Benchmark: Batch 57 - Ancient Tamil Salterns (Uppalam) & Umanar Caravan Logistics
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
    "id": "UPP-01",
    "title": "Uppalam otham tidal inundation, Baume staging and dawn salt scraping",
    "query": "How did uppalar admit spring-tide otham seawater through madai sluices into reservoir and condenser beds, decant the pickle at 25.7 degrees Baume into crystallizer pans, and scrape the salt at dawn?",
    "expected_slugs": [
      "technology-uppalam-marine-tidal-inundation-solar-fractional-crystallization-and-salt-scraping-technology"
    ]
  },
  {
    "id": "UPP-02",
    "title": "Umanar convoy logistics and straw-bale salt packing",
    "query": "How was an Umanar uppu-sattu convoy engineered, with yoked bullock pairs, spare axles, straw-lined palm-mat salt packing and 15-20 km daily stages on trans-peninsular routes from Coromandel to Kongu and the Western Ghats?",
    "expected_slugs": [
      "technology-umanar-bullock-cart-caravan-logistics-salt-packing-and-trans-peninsular-barter-technology"
    ]
  },
  {
    "id": "UPP-03",
    "title": "Usiglio sequence and magnesium bittern separation chemistry",
    "query": "In the Usiglio precipitation sequence, why must the magnesium bittern of MgCl2, MgSO4 epsomite and carnallite be separated above 29-30 Baume from halite after gypsum CaSO4 drops out?",
    "expected_slugs": [
      "concept-seawater-halite-fractional-precipitation-and-magnesium-bittern-separation-chemistry"
    ]
  },
  {
    "id": "UPP-04",
    "title": "Uman-kudi caravan kinship and uppum nellum ner-kallu",
    "query": "What was the Uman-kudi nomadic caravan kinship of umanar and umatti families, and the uppum nellum ner-kallu rule of white-stone salt at par with paddy?",
    "expected_slugs": [
      "concept-sangam-uman-kudi-nomadic-caravan-kinship-and-uppum-nellum-ner-kallu-barter-economics"
    ]
  },
  {
    "id": "UPP-05",
    "title": "Siddha Indu uppu vs Samuthira uppu therapeutics",
    "query": "Why does Siddha medicine treat Indu uppu Sindhu rock salt as cooling and tridosha-balancing but Samuthira uppu sea salt as heating, and how does salt support gastric HCl and digestive homeostasis?",
    "expected_slugs": [
      "concept-siddha-indu-uppu-and-samuthira-uppu-mineral-therapeutics-and-digestive-homeostasis"
    ]
  },
  {
    "id": "UPP-06",
    "title": "Terracotta tally tokens and spoked Umanar carts",
    "query": "What were the heavy spoked Umanar bullock carts with iron tyres and achaani linchpins, straw salt bales, and terracotta tally tokens used to count bales and tolls?",
    "expected_slugs": [
      "artifact-heavy-spoked-umanar-bullock-carts-straw-salt-bales-and-terracotta-tally-tokens"
    ]
  },
  {
    "id": "UPP-07",
    "title": "Uman guild confederacies and saltern tenure assemblies",
    "query": "How did Uman guild confederacies and coastal saltern tenure assemblies allot uppalam-pangu pan shares, set the madai-murai sluice rota and negotiate joint toll compacts?",
    "expected_slugs": [
      "institution-uman-guild-confederacies-and-coastal-saltern-tenure-assemblies"
    ]
  },
  {
    "id": "UPP-08",
    "title": "Narrinai and Akanannuru poetry on saltern pan landscapes",
    "query": "Which Sangam Narrinai and Akanannuru poems depict Umanar caravans and saltern pan landscapes, including Ammuvanar's umatti cry nellum uppum nere in Akanannuru 140?",
    "expected_slugs": [
      "text-sangam-narrinai-and-akanannuru-poetry-on-umanar-caravans-and-saltern-pan-landscapes"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 57 - Ancient Tamil Salterns (Uppalam) & Umanar Caravan Logistics")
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
