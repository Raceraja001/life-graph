#!/usr/bin/env python3
"""
Benchmark: Batch 61 - Ancient Kaveri Sholapith Carving (Netti-Velai), Aeschynomene aspera Marsh Harvesting & Temple Miniature Sculpture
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
    "id": "NET-01",
    "title": "Rotary spiral slicing of netti billets into continuous ribbons",
    "query": "How is a peeled netti (Aeschynomene aspera) billet rotated against a long broad razor knife held almost flat so the pith cylinder unrolls into one continuous paper-thin spiral ribbon 0.2-0.5 mm thick, then pressed under a plank and planed into sheets?",
    "expected_slugs": [
      "technology-aeschynomene-aspera-reed-peeling-cylindrical-pith-slicing-and-sheet-planing-technology"
    ]
  },
  {
    "id": "NET-02",
    "title": "Tamarind seed starch gum, mica and gold leaf on netti work",
    "query": "How do Thanjavur netti workers make puliyankottai pasai tamarind seed gum by roasting, husking and boiling tamarind kernel powder, and use it with scalpel-cut jali and mica (abhrakam) and thanga ilai gold leaf on pith sheets?",
    "expected_slugs": [
      "technology-netti-velai-scalpel-micro-carving-tamarind-gum-adhesion-and-gold-leaf-embellishment"
    ]
  },
  {
    "id": "NET-03",
    "title": "Kaththi single-bevel razor, sanaikkal strop and softwood carving table",
    "query": "Describe the netti-velai toolkit: a 25-35 cm single-bevel carbon steel kaththi razor for slicing pith, needle-pointed scalpels, sanaikkal whetstone and leather strop, bone folders, and a soft mango-wood carving plank that protects the blade edge.",
    "expected_slugs": [
      "artifact-curved-kaththi-pith-slicing-razors-fine-scalpels-and-softwood-carving-tables"
    ]
  },
  {
    "id": "NET-04",
    "title": "Pith replicas of the Big Temple vimana, vahanas and bridal kireedam",
    "query": "Sholapith netti miniature replica of the Brihadisvara Big Temple vimana with octagonal sikhara and Nandi mandapa, pith processional vahanas, thalaikattu headgear and kireedam bridal crowns.",
    "expected_slugs": [
      "artifact-sholapith-miniature-temple-gopurams-processional-vahanas-and-bridal-crowns"
    ]
  },
  {
    "id": "NET-05",
    "title": "Unlignified parenchyma honeycomb, 0.05-0.08 g/cm3 and hygroscopic pliability",
    "query": "Why is shola pith of Aeschynomene aspera really unlignified secondary xylem parenchyma in an air-filled closed-cell honeycomb with density 0.05-0.08 g/cm3, lighter than balsa, and hygroscopic so it turns pliable when humidified?",
    "expected_slugs": [
      "concept-aeschynomene-aspera-parenchymatous-spongy-cell-matrix-and-hygroscopic-pliability"
    ]
  },
  {
    "id": "NET-06",
    "title": "Post-monsoon Thai-Masi wading harvest of netti hydrophyte stands",
    "query": "Annual leguminous hydrophyte netti with Rhizobium root nodules springing up in waterlogged eri tank beds and paddy margins of the Kaveri delta after monsoon floods, harvested waist-deep in Thai-Masi with seed pods left to shatter for next season.",
    "expected_slugs": [
      "concept-kaveri-marshland-hydrophyte-cyclical-harvesting-and-wetland-reed-ecology"
    ]
  },
  {
    "id": "NET-07",
    "title": "Utsava alankaram brotherhoods and Thanjavur Netti Works GI cooperative",
    "query": "Netti thozhilalar family workshops and utsava alankaram brotherhoods taking temple festival decoration contracts, the netti artisans' cooperative society, Poompuhar outlets and the Thanjavur Netti Works Geographical Indication.",
    "expected_slugs": [
      "institution-netti-thozhilalar-guilds-and-temple-utsava-alankaram-cooperative-brotherhoods"
    ]
  },
  {
    "id": "NET-08",
    "title": "Papanasam 108 Sivalingam temple and netti marsh cluster",
    "query": "Papanasam on the Kaveri between Thanjavur and Kumbakonam, home of the 108 Sivalingam Ramalingaswamy temple, whose marshy ground supplied netti stems for the sholapith craft cluster.",
    "expected_slugs": [
      "place-papanasam-ancient-kaveri-marsh-sholapith-and-netti-haven"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 61 - Ancient Kaveri Sholapith Carving (Netti-Velai), Aeschynomene aspera Marsh Harvesting & Temple Miniature Sculpture")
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
