#!/usr/bin/env python3
"""
Benchmark: Batch 58 - Ancient Tamil Shell Inlay, Chank Bangle Sawing & Shankha Lapidary Craftsmanship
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
    "id": "CHG-01",
    "title": "Five-stage chank reduction with crescent-arc saw kerf",
    "query": "Five-stage chank bangle reduction: apex knocking with a hammerstone, then a crescent-arc saw with a 4 to 6 cm chord sweeping a 0.8 to 1.2 mm kerf at 60 to 90 strokes per minute in wet quartz-sand slurry, columella knock-out with an iron drift, and tapered mandrel truing yielding 2 to 4 rings per shell",
    "expected_slugs": [
      "technology-turbinella-pyrum-sacred-chank-curved-saw-bangle-sectioning-and-grinding-technology"
    ]
  },
  {
    "id": "CHG-02",
    "title": "Herringbone grooves packed with 3:1 lac-cinnabar and cuttlebone buffing",
    "query": "Chevron, herringbone and twisted-rope grooves 0.3 to 0.6 mm deep cut with a triangular-section iron graver, packed with hot Kerria lacca stick-lac compounded 3:1 with cinnabar sadhilingam, scraped flush and buffed with quartz flour and powdered cuttlebone",
    "expected_slugs": [
      "technology-chank-bangle-surface-grooving-vermilion-lac-inlay-and-quartz-abrasive-polishing-technology"
    ]
  },
  {
    "id": "CHG-03",
    "title": "Three-level crossed-lamellar aragonite laths and work of fracture",
    "query": "Three-level hierarchical crossed-lamellar architecture with second-order lamels tilted plus or minus 45 degrees and third-order aragonite laths 0.1 to 0.3 micrometres thick; crack deflection, channel cracking and lamel pull-out raise work of fracture two to three orders of magnitude, so the chank must be sawn not split",
    "expected_slugs": [
      "concept-calcium-carbonate-aragonite-lamellar-microstructure-and-fracture-toughness-of-turbinella-pyrum"
    ]
  },
  {
    "id": "CHG-04",
    "title": "Valai negizhthal pasalai pallor and karpu",
    "query": "Akam convention where the thalaivi's white chank valai loosens and slips off (valai negizhthal) as her forearm wastes with pasalai pallor during the thalaivan's pirivu separation, revealing grief to the thozhi, while the unbroken bangle signals karpu marital chastity",
    "expected_slugs": [
      "concept-sangam-chank-bangle-symbolism-marital-chastity-and-thalaivan-separation-wasting-aesthetics"
    ]
  },
  {
    "id": "CHG-05",
    "title": "Paar banks, 2.25 inch Hornell threshold and columella plait count",
    "query": "Carnivorous chank preying on polychaete worms on Gulf of Mannar sandy-silt paars at 8 to 20 metres, graded by the 2.25 inch Hornell body-whorl diameter threshold, columella plait count of three to four oblique folds, whorl count and dextral idampuri versus sinistral coiling",
    "expected_slugs": [
      "concept-gulf-of-mannar-shallow-bank-chank-diving-ecology-and-columella-spiral-morphometry"
    ]
  },
  {
    "id": "CHG-06",
    "title": "Blowing conch mouthpiece and lip-buzzed spiral horn",
    "query": "Sangu blowing trumpet made by grinding off the apex into a 1 to 2 cm mouthpiece so the spiral cavity acts as a lip-buzzed resonating horn for temple ritual and the porch sangu war conch, alongside bow-drilled columella barrel beads and broad incised bangles",
    "expected_slugs": [
      "artifact-incised-chank-bangles-shell-beads-and-conch-blowing-trumpets"
    ]
  },
  {
    "id": "CHG-07",
    "title": "Kolchoi on the Tamirabarani estuary 6 km inland and 785 BCE date",
    "query": "Kolchoi of the Periplus and Ptolemy on the Tamirabarani estuary in Thoothukudi district, now about 6 km inland from delta progradation, excavated in 1968-69 and 2019-21 with sawn chank, Tamil-Brahmi sherds, ring wells and an 8th century BCE radiocarbon date",
    "expected_slugs": [
      "place-korkai-ancient-pandya-sacred-chank-sawing-and-shell-craft-haven"
    ]
  },
  {
    "id": "CHG-08",
    "title": "Pattangatti headmen and auctioned rights per thousand shells",
    "query": "Parathavar diver collectives under hereditary pattangatti headmen allocating banks and boats, a Pandya crown monopoly claiming every sinistral valampuri and a royal share of the catch, and later Nayak, Dutch VOC and Madras Presidency renters auctioning chank-fishing rights by the thousand shells",
    "expected_slugs": [
      "institution-valampuri-chank-harvester-guilds-and-pandya-state-shell-monopoly-boards"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 58 - Ancient Tamil Shell Inlay, Chank Bangle Sawing & Shankha Lapidary Craftsmanship")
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
