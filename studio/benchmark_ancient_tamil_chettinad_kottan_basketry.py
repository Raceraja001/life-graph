#!/usr/bin/env python3
"""
Benchmark: Batch 62 - Ancient Tamil Chettinad Kottan Palmyra Palm-Leaf Basketry & Geometric Structural Weaving (Kottan-Kavin-Kalai)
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
    "id": "KOT-01",
    "title": "Kuruthu olai spear frond, eerkku midrib stripping and sinnu-kathi sizing",
    "query": "Unopened ivory kuruthu olai spear frond of Borassus flabellifer cut before it opens, eerkku midrib stripped out with a thumbnail, sun-dried one to two days then shade-cured indoors to stay supple, and sized into uniform 3 to 12 mm ribbons on a brass sinnu-kathi slicing blade for Chettinad kottan",
    "expected_slugs": [
      "technology-kuruthu-olai-tender-palm-leaf-curing-splitting-and-sizing-technology"
    ]
  },
  {
    "id": "KOT-02",
    "title": "Iru-madi pinnal double-walled bias plait and vaai kattudhal rim",
    "query": "Iru-madi pinnal double-walled diagonal bias plaiting at 45 degrees to the base edge, strips folded back down at the mouth into an inner plain skin, self-locking tessellation stiff against crushing, and vaai kattudhal rim binding with a split bamboo or cane hoop cross-laced between the two walls",
    "expected_slugs": [
      "technology-diagonal-double-walled-iru-madi-pinnal-plaiting-and-rim-binding-technology"
    ]
  },
  {
    "id": "KOT-03",
    "title": "Graduated nested seervarisai kottans with telescoping moodi lids",
    "query": "Graduated nest of square lidded seervarisai kottan palm baskets fitting one inside the next like Russian dolls into a single cube, telescoping moodi lids, outer checks and diamonds in sappan red, turmeric and indigo, bride's name plaited into the lid",
    "expected_slugs": [
      "artifact-geometric-checkered-seervarisai-kottan-nested-storage-baskets-and-lids"
    ]
  },
  {
    "id": "KOT-04",
    "title": "Brass-trimmed vetrilai kottan and polished bone creasing bodkins",
    "query": "Small vetrilai kottan betel casket with hammered brass sheet trim on rim and corners fixed by brass pins, brass corner caps and hasp, and polished buffalo bone creasing bodkins and folders that lift crossings to tuck strip ends through the double wall",
    "expected_slugs": [
      "artifact-brass-trimmed-vetrilai-kottan-dowry-caskets-and-bone-creasing-bodkins"
    ]
  },
  {
    "id": "KOT-05",
    "title": "Sclerenchyma fibre anisotropy and hygroscopic kottan breathability below mould water activity",
    "query": "Palmyra lamina lignocellulosic composite with sclerenchyma-capped vascular bundles strong in tension along the grain, hygroscopic cell walls at equilibrium moisture content and a breathing plait keeping stored grain and betel nut below the water activity for Aspergillus mould in the kottan",
    "expected_slugs": [
      "concept-borassus-flabellifer-foliar-tensile-mechanics-and-hygroscopic-breathability"
    ]
  },
  {
    "id": "KOT-06",
    "title": "Sappanwood brazilein and alum lake on boiled palm strips",
    "query": "Palm strips boiled in sappanwood pathimugam dye where brazilin oxidises to brazilein, manjistha Rubia cordifolia alizarin and purpurin chelated by alum Al3+ into an insoluble lake, light-fugitive turmeric curcumin, indigo over turmeric for green, waxy leaf cuticle resisting cold dyeing of kottan strips",
    "expected_slugs": [
      "concept-botanical-mordant-dyeing-of-palm-strips-and-chromatic-longevity-chemistry"
    ]
  },
  {
    "id": "KOT-07",
    "title": "Aachi courtyard plaiting sisterhoods and the M.Rm.Rm. Cultural Foundation revival",
    "query": "Aachi wives running joint households while Nagarathar men ran money-lending firms in Burma, mother-to-daughter kottan plaiting in mansion courtyards and thinnai with rural women plaiters for hire, revived from the 1990s by Visalakshi Ramaswamy's M.Rm.Rm. Cultural Foundation Karaikudi",
    "expected_slugs": [
      "institution-chettinad-aachi-plaiting-guilds-and-rural-artisan-weaver-sisterhoods"
    ]
  },
  {
    "id": "KOT-08",
    "title": "Kanadukathan, Chettinad Palace of Raja Sir Annamalai Chettiar",
    "query": "Kanadukathan Nagarathar village at 10.1583 N 78.7833 E in Sivaganga district 10 km north of Karaikudi, Chettinad Palace built in 1912 by Raja Sir Annamalai Chettiar, Burma-teak pillared mansions, oorani tanks and palmyra groves, kottan basketry haven",
    "expected_slugs": [
      "place-kanadukathan-ancient-chettinad-palmyra-kottan-basketry-haven"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 62 - Ancient Tamil Chettinad Kottan Palmyra Palm-Leaf Basketry & Geometric Structural Weaving (Kottan-Kavin-Kalai)")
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
