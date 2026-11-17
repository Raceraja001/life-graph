#!/usr/bin/env python3
"""
Benchmark: Batch 59 - Arikamedu Drawn Glass Beads, Furnace Pyrotechnics & Indo-Pacific Maritime Bead Trade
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
    "id": "GLS-01",
    "title": "Lada iron mandrel tube drawing with kokki hook and heat-rounding at Papanaidupet",
    "query": "How does the lada technique documented by Peter Francis at Papanaidupet push a pointed iron lada into the furnace gather while a kokki hook pulls a hollow glass tube, chop it into seed segments and heat-round them in an iron pan with lime-ash charcoal paste plugging the bore?",
    "expected_slugs": [
      "technology-arikamedu-drawn-glass-cane-bead-furnace-and-sorting-technology"
    ]
  },
  {
    "id": "GLS-02",
    "title": "Reh mineral soda vs Salicornia plant ash, fritting and cuprite copper-red redox",
    "query": "How was a glass batch of feldspathic sand fluxed with reh mineral soda or Salicornia and Suaeda halophyte plant ash fritted at 750 to 850 degrees, founded with thuruthi bellows, and coloured by redox: Cu2+ turquoise, reduced cuprite Cu2O opaque red, cobalt blue and lead-tin yellow PbSnO3?",
    "expected_slugs": [
      "technology-glass-batch-smelting-plant-ash-fluxing-and-mineral-colorant-pyrotechnics"
    ]
  },
  {
    "id": "GLS-03",
    "title": "Mutisalah bridewealth, Hepu and Silla burials, Zhizo trade-wind beads",
    "query": "Trace Indo-Pacific beads from Arikamedu to Mantai, Khlong Thom, Kuala Selinsing and Oc Eo, the mutisalah and muti tanah bridewealth beads of Timor and Sumba, Han Hepu tombs and Korean Silla burials, and African trade-wind beads at Unguja Ukuu, Chibuene and Mapungubwe in Wood's Zhizo series.",
    "expected_slugs": [
      "concept-indopacific-monochrome-glass-bead-trade-network-and-maritime-dispersal"
    ]
  },
  {
    "id": "GLS-04",
    "title": "m-Na-Al 1 low-uranium high-barium glass with zircon monazite U/Th signature",
    "query": "What is the Dussubieux and Gratuze LA-ICP-MS fingerprint of m-Na-Al HASS glass: Al2O3 5 to 15 percent from feldspathic sand, MgO and K2O below 1.5 percent, high uranium, zirconium and barium with U/Th from zircon and monazite sands, and the low-uranium m-Na-Al 1 subgroup?",
    "expected_slugs": [
      "concept-ancient-tamil-glass-chemical-composition-high-alumina-soda-silica-mineralogy"
    ]
  },
  {
    "id": "GLS-05",
    "title": "Mekalai kinkini girdles, kaazhakam bead-shops and Maruvurppakkam mani sellers",
    "query": "Which Sangam texts describe mani, kaazh and kovai bead strings, the mekalai girdle with kinkini bells, kaazhakam bead-shops and mani-vinaignar of Maduraikkanji, Pattinappalai's pearl of the southern sea and coral of the eastern sea, and Silappatikaram's Maruvurppakkam bead sellers?",
    "expected_slugs": [
      "concept-sangam-literature-descriptions-of-sparkling-gem-and-glass-ornaments"
    ]
  },
  {
    "id": "GLS-06",
    "title": "Pathanidu thottil annealing troughs, lada-tip tube ends and perforated sherd sorters",
    "query": "What tools survive in Begley's Trench AA: pathanidu thottil clay annealing troughs, iron-oxide stains inside perforations and cone-shaped lada-tip tube ends from iron mandrels, clay-coated mandrels with ash slip, and perforated sherd plaques with graded holes used as bead sorters?",
    "expected_slugs": [
      "artifact-clay-glass-annealing-troughs-mandrels-and-perforated-bead-sorters"
    ]
  },
  {
    "id": "GLS-07",
    "title": "Gold-foil sandwich beads, stratified eye beads and crucibles with Roman cullet",
    "query": "Describe stratified eye beads, mosaic millefiori chequer beads and gold-foil sandwich glass beads alongside thick-walled clay crucibles with vesicular melt-line rims holding partly melted cullet of Roman blue-green vessel shards and frit lumps with unreacted quartz.",
    "expected_slugs": [
      "artifact-indopacific-glass-beads-mosaic-eye-beads-and-glass-cullet-crucibles"
    ]
  },
  {
    "id": "GLS-08",
    "title": "Periplus 60 sangara and kolandiophonta, Ptolemy VII.1.14 Podouke emporion",
    "query": "What does Periplus section 60 say of Kamara, Poduke and Sopatma, the sangara lashed dugouts and kolandiophonta ships crossing to Chryse, hyalos arge raw glass imports, and Ptolemy's Geography VII.1.14 Podouke emporion on the Soringoi coast near the Chaberos?",
    "expected_slugs": [
      "text-periplus-maris-erythraei-and-ptolemy-records-on-poduke-glass-bead-trade"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 59 - Arikamedu Drawn Glass Beads, Furnace Pyrotechnics & Indo-Pacific Maritime Bead Trade")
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
