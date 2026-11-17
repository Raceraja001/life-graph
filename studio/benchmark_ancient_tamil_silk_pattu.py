#!/usr/bin/env python3
"""
Benchmark: Batch 58 - Silk Sericulture, Kanchipuram Pit-Loom Weaving & Zari Metallurgy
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
    "id": "PAT-01",
    "title": "Korvai three-shuttle pinnal interlock by periya nesavaalar and sinna aal",
    "query": "In Kanchipuram korvai weaving, how do the periya nesavaalar with the body udal shuttle and the sinna aal with two karai border shuttles loop body and border wefts into a pinnal dovetail interlock in the open shed before the achu reed beats, weaving only 12 to 18 centimetres a day?",
    "expected_slugs": [
      "technology-kanchipuram-korvai-interlocked-weft-three-shuttle-pit-loom-weaving-technology"
    ]
  },
  {
    "id": "PAT-02",
    "title": "Charka reeling with chambon croisure, poovanthi soda-ash degumming and kili-pachai dyeing",
    "query": "How is Bombyx mori silk charka-reeled through a button guide with chambon croisure, degummed in poovanthi soap-nut and soda-ash lye at 95 to 98 degrees with 22 to 26 percent weight loss, and mordant-dyed with padikaaram alum, kadukkai, chaaya ver and avuri indigo for kili-pachai green?",
    "expected_slugs": [
      "technology-mulberry-silkworm-degumming-charka-filament-reeling-and-natural-mordant-dyeing-technology"
    ]
  },
  {
    "id": "PAT-03",
    "title": "GAGAGS fibroin Silk II antiparallel beta-sheets and 6:6:1 H-chain L-chain P25 unit",
    "query": "Explain the fibroin H-chain 390 kDa disulphide-linked to the L-chain with P25 in a 6:6:1 unit, GAGAGS hexapeptide repeats folding into antiparallel Silk II beta sheets of Marsh, Corey and Pauling 1955 with 3.5 and 5.7 angstrom spacings, and 0.5 GPa tensile strength.",
    "expected_slugs": [
      "concept-silk-fibroin-and-sericin-protein-crystallography-and-tensile-strength-biochemistry"
    ]
  },
  {
    "id": "PAT-04",
    "title": "Jandri draw-plate silver wire, badla flattening, amalgam fire-gilding and 243 zari figure",
    "query": "How is pure zari jarigai made by drawing 99.9 percent silver through jandri draw-plates with annealing, flattening it into badla ribbon, mercury amalgam fire-gilding or cyanide electroplating, wrapping a silk core, the burn test, and the 243 silver-to-gold wrapping figure?",
    "expected_slugs": [
      "concept-ancient-tamil-pure-silver-and-gold-wire-drawing-and-silk-core-zari-metallurgy"
    ]
  },
  {
    "id": "PAT-05",
    "title": "Nalliyakkodan's kalingam gift, Pekan's shawl and Maduraikkanji naalangaadi cloth",
    "query": "Which Sangam idylls describe Nalliyakkodan clothing poor bards in new kalingam, Pekan giving his shawl to a shivering peacock, and fine many-coloured cloth sold in the naalangaadi and allangaadi markets of Madurai?",
    "expected_slugs": [
      "concept-sangam-sirupanarruppadai-and-maduraikkanji-descriptions-of-fine-gauze-kalingam-and-pattu"
    ]
  },
  {
    "id": "PAT-06",
    "title": "Brass pithalai andaa degumming vats, sembu kopparai and kandu-sutrum raatai",
    "query": "What were the pithalai andaa brass degumming vats with hanks turned on bamboo kol rods, sembu kopparai copper dye boilers acting as a copper co-mordant, avuri thottil indigo vats, kandu-sutrum raatai pirn winders and paavu-kuchi street warping pegs?",
    "expected_slugs": [
      "artifact-brass-water-degumming-vats-copper-dye-boilers-and-bamboo-spool-reeling-charkas"
    ]
  },
  {
    "id": "PAT-07",
    "title": "Pattunulkarar Sourashtra weavers and Queen Mangammal's 1704 proclamation",
    "query": "How were Gujarati-origin Pattunulkarar Sourashtra silk weavers recognised by Queen Mangammal's 1704 Madurai proclamation, and how did mudalaali master weavers' munpanam advances and temple parivattam mirasu and mandagappadi rights organise silk weaving?",
    "expected_slugs": [
      "institution-salia-and-pattunulkarar-master-weaver-guilds-and-temple-pattu-endowment-trusts"
    ]
  },
  {
    "id": "PAT-08",
    "title": "Chola thari-irai loom tax, pattadai-nulaayam and Kasakudi plate immunities",
    "query": "Which Pallava and Chola inscriptions record the thari-irai loom tax, the pattadai-nulaayam silk-yarn due and saaliya-thari levies assigned to temples, Kasakudi and Tandantottam plate immunities, and Rajaraja's vastram endowments for the deity?",
    "expected_slugs": [
      "text-chola-and-pallava-epigraphs-on-pattudai-royal-silk-taxation-and-deity-vastra-grants"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 58 - Silk Sericulture, Kanchipuram Pit-Loom Weaving & Zari Metallurgy")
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
