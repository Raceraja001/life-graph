#!/usr/bin/env python3
"""
Benchmark: Batch 57 - Ancient Tamil Sesame (Ellu) & Marachekku Cold-Pressed Oil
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
    "id": "ELU-01",
    "title": "Marachekku gyrating pestle cold pressing and kasadu clarification",
    "query": "How does the slanted ulakkai pestle gyrate inside the wooden ural at 4 to 6 revolutions per minute to cold-press sesame below 40 degrees Celsius, followed by sun-settling, kasadu sediment decantation and vadikattuthal cloth filtration?",
    "expected_slugs": [
      "technology-marachekku-rotary-wooden-mortar-pestle-cold-pressing-and-oil-clarification-technology"
    ]
  },
  {
    "id": "ELU-02",
    "title": "Ellu flotation cleaning and palm jaggery blending",
    "query": "Why do oil pressers winnow sesame on the muram, flotation-wash it, sun-dry it to 5 to 6 percent moisture and blend 5 to 10 percent panang karupatti palm jaggery into the charge to bind fines and accelerate antioxidant-stabilized settling?",
    "expected_slugs": [
      "technology-ellu-seed-cleaning-palm-jaggery-blending-and-antioxidant-stabilized-oil-settling-technology"
    ]
  },
  {
    "id": "ELU-03",
    "title": "Sesamolin hydrolysis to sesamol and Rancimat stability",
    "query": "How does acetal-linked sesamolin hydrolyse into free sesamol (3,4-methylenedioxyphenol) and sesaminol whose phenolic hydroxyl quenches lipid peroxyl radicals, extending Rancimat oxidative induction time despite 40 percent linoleic acid?",
    "expected_slugs": [
      "concept-sesamol-and-sesamolin-lignan-antioxidant-biochemistry-and-thermal-stability"
    ]
  },
  {
    "id": "ELU-04",
    "title": "Mullai intercropping and bullock newton-metre torque",
    "query": "How was rain-fed sesame intercropped with varagu, samai and kollu in the Mullai tract, and how many newton-metres of torque does a draught bullock pulling 400 to 600 newtons on a 4 metre sweep lever arm generate?",
    "expected_slugs": [
      "concept-sangam-mullai-ellu-intercropping-draught-bullock-torque-mechanics-and-agro-ecology"
    ]
  },
  {
    "id": "ELU-05",
    "title": "Nallennai Snanam stratum corneum and TEWL",
    "query": "What is the Siddha Nallennai Snanam Saturday oil bath washed off with seeyakkai, and how do stratum corneum lipid lamellae, reduced transepidermal water loss and percutaneous linoleic acid penetration explain its Pitta-cooling udal soodu effect?",
    "expected_slugs": [
      "concept-siddha-nallennai-snanam-cooling-therapeutics-and-dermal-sesame-lipid-absorption"
    ]
  },
  {
    "id": "ELU-06",
    "title": "Albizia lebbeck Vaagai mortar and granite counterweights",
    "query": "Why is Albizia lebbeck Vaagai heartwood with interlocked grain, 0.65 grams per cubic centimetre density and a self-lubricating oil-saturated friction surface used for marachekku mortars loaded by 50 to 150 kilogram granite counterweight boulders?",
    "expected_slugs": [
      "artifact-albizia-lebbeck-vaagai-wood-marachekku-mortars-and-heavy-stone-counterweights"
    ]
  },
  {
    "id": "ELU-07",
    "title": "Kangayam Noyyal-Amaravathi sesame belt and Sivanmalai",
    "query": "Which Kongu Nadu town on the Noyyal-Amaravathi interfluve near the Sivanmalai hill shrine in Tiruppur district combined a rain-fed red-soil sesame belt, Kangayam bulls driving Vaagai-wood marachekku presses and weekly ellu shandies?",
    "expected_slugs": [
      "place-kangayam-ancient-kongu-marachekku-sesame-and-oil-press-haven"
    ]
  },
  {
    "id": "ELU-08",
    "title": "Gold kalanju perpetual loans paid as daily uzhakku oil",
    "query": "How did donors deposit gold kalanju or 96 sava-muva-peradu sheep with an Ennai Vaanigar or Sankarappadi oil-presser guild that accepted it as a perpetual loan and paid interest as a daily uzhakku of sesame oil for a Nandha-vilakku lamp?",
    "expected_slugs": [
      "institution-ennai-vaanigar-oil-presser-guilds-and-temple-nandha-vilakku-endowment-trusts"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 57 - Ancient Tamil Sesame (Ellu) & Marachekku Cold-Pressed Oil")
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
