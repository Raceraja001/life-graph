#!/usr/bin/env python3
"""
Benchmark: Batch 63 - Ancient Tamil Blacksmithing Agricultural Edge-Tool Forging (KOL-01..08)
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
  {
    "id": "KOL-01",
    "title": "Paired leather thuruthi bellows, tuyere forced-blast and charcoal hearth",
    "query": "How did Tamil village blacksmiths use animal hide leather thuruthi bellows and forced air blast charcoal hearths to heat wrought iron to forge-welding temperatures?",
    "expected_slugs": [
      "technology-leather-thuruthi-bellows-forced-blast-charcoal-hearth-smelting-and-forging-technology"
    ]
  },
  {
    "id": "KOL-02",
    "title": "Differential clay slurry coating, water quenching and patham kattudhal tempering",
    "query": "Explain the differential clay slurry coating and water quenching technique patham kattudhal used by traditional bladesmiths to temper sickle edges while keeping the spine ductile.",
    "expected_slugs": [
      "technology-differential-clay-slurry-water-quenching-and-patham-kattudhal-edge-tempering-technology"
    ]
  },
  {
    "id": "KOL-03",
    "title": "Serrated kadhir aruval sickle and forward-weighted vetru aruval billhook",
    "query": "Describe the metallurgical design of the curved serrated kadhir aruval paddy harvesting sickle and the heavy wood-clearing vetru aruval billhook.",
    "expected_slugs": [
      "artifact-high-carbon-kadhir-aruval-harvesting-sickle-and-vetru-aruval-billhook"
    ]
  },
  {
    "id": "KOL-04",
    "title": "Socketed wrought-iron mammutti spade and forged triangular kozhu plowshare tip",
    "query": "What were the forged heavy iron mammutti ditch-digging spades and wear-resistant kozhuk-kallu plowshares fitted to wooden ard plows in Marutham agriculture?",
    "expected_slugs": [
      "artifact-heavy-wrought-iron-mammutti-spade-and-furrow-penetrating-kozhuk-kallu-plowshare"
    ]
  },
  {
    "id": "KOL-05",
    "title": "Martensitic wear resistance against phytolith silica and pearlite shock absorption",
    "query": "How does the martensite-pearlite microstructural hardness gradient across a forged blade edge resist abrasive wear against silica-rich paddy stems without brittle shattering?",
    "expected_slugs": [
      "concept-martensite-pearlite-microstructural-gradient-and-cutting-edge-tribology"
    ]
  },
  {
    "id": "KOL-06",
    "title": "Acacia charcoal carbon diffusion, fayalite slag flux and forge welding",
    "query": "How does solid-state carbon diffusion from dense acacia charcoal fuel facilitate carburization and forge welding of laminated iron blade billets?",
    "expected_slugs": [
      "concept-high-silica-charcoal-carbon-diffusion-and-iron-forge-welding-kinetics"
    ]
  },
  {
    "id": "KOL-07",
    "title": "Wetland hydraulic expansion, felling axes and kollach-chaani craft sovereignty",
    "query": "What role did blacksmith technology and iron metallurgy play in enabling Sangam Marutham agrarian expansion across fertile river basins?",
    "expected_slugs": [
      "concept-sangam-marutham-agricultural-expansion-and-kol-uloc-craft-guild-sovereignty"
    ]
  },
  {
    "id": "KOL-08",
    "title": "Ayakkadai community smithy, kalam-vari dues and seasonal plow servicing",
    "query": "How did communal Ur-Kollar village blacksmith guilds and ayakkadai smithy workshops maintain agrarian implements under traditional grain-share tenures?",
    "expected_slugs": [
      "institution-ur-kollar-village-smithy-guilds-and-ayakkadai-plowshare-repair-endowments"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 63 - Ancient Tamil Blacksmithing Agricultural Edge-Tool Forging (KOL-01..08)")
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
