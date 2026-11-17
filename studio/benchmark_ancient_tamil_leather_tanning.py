#!/usr/bin/env python3
"""
Benchmark: Batch 60 - Ancient Tamil Vegetable Leather Tanning, Avaram-Bark Chemistry & Military Leather Craft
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
    "id": "LTH-01",
    "title": "Counter-current tan pits with avaram proanthocyanidin and kadukkai chebulagic liquor",
    "query": "How did tanners combine Senna auriculata avaram bark condensed catechol proanthocyanidin tannin at 15 to 22 percent with Terminalia chebula kadukkai chebulagic and chebulinic acid ellagitannins in a counter-current series of tan pits over 3 to 6 weeks avoiding case-hardening, with ellagic bloom and East India tanned kips?",
    "expected_slugs": [
      "technology-ancient-tamil-vegetable-tanning-avaram-bark-and-kadukkai-liquor-technology"
    ]
  },
  {
    "id": "LTH-02",
    "title": "Dubbin stuffing, seed-pressed shagreen grain and dammar-beeswax sealing",
    "query": "How was sammed bark-tanned leather stuffed with sesame nallennai, castor ricinoleic oil and tallow kozhuppu as dubbin at 20 to 25 percent, buffed with shark-skin rasps and pumice, given seed-pressed shagreen pebbled grain for sword grips, and sealed with thaen-mezhugu beeswax and kungiliyam dammar resin?",
    "expected_slugs": [
      "technology-leather-oil-currying-shagreen-buffing-and-water-repellent-wax-finishing"
    ]
  },
  {
    "id": "LTH-03",
    "title": "Gly-X-Y triple helix hydrogen bonds and shrinkage temperature from 60 to beyond 85 degrees",
    "query": "Explain how polyvalent multipoint hydrogen bonding of proanthocyanidins to the Gly-X-Y hydroxyproline collagen triple helix with 67 nm D-period raises the hydrothermal shrinkage temperature Ts from 60 to 65 degrees Celsius in raw hide to 80 to 85 for catechol tannage and beyond 85 to 90 with alum retannage.",
    "expected_slugs": [
      "concept-condensed-tannin-collagen-crosslinking-biochemistry-and-shrinkage-temperature"
    ]
  },
  {
    "id": "LTH-04",
    "title": "Ambaraathoonii quivers, vaal-urai scabbards and kachchai belts of Sangam puram warfare",
    "query": "Survey Sangam puram warfare leather where thol means both hide and shield: round kidugu bucklers, ambaraathoonii thoonii quivers on baldrics, vaal-urai scabbards, kachchai belts, shrink-tight wet rawhide spear lashings, and the todi kaivalai archer arm-guard against bowstring slap.",
    "expected_slugs": [
      "concept-sangam-military-leather-craft-quivers-scabbards-shields-and-drum-heads"
    ]
  },
  {
    "id": "LTH-05",
    "title": "Kangayam breed fallen-stock hides, butt flay cuts and uvar mann wet salting",
    "query": "How were fallen dead-stock hides of Kangayam breed bulls grazed in fenced Kongu pattis flayed by a ventral jaw-to-tail cut sparing the butt from flay cuts, wet-salted with uvar mann at 30 to 40 percent of hide weight against hair slip, and shade-pegged as flint hides dusted against Dermestes beetles?",
    "expected_slugs": [
      "concept-dharapuram-and-kongu-cattle-hide-flaying-salting-and-drying-ecology"
    ]
  },
  {
    "id": "LTH-06",
    "title": "Iron-ringed ulakkai bark pestles, sunnambu-kuzhi pits and two-handled vaangi on the kattai beam",
    "query": "Describe the thol-padanidum kalam toolkit: ural mortars with iron poon-ringed ulakkai pestles crushing avaram bark grist, puddled-clay sunnambu-kuzhi lime pits, and the two-handled iron crescent half-moon vaangi knife drawn over a sloping kattai tanner's beam, with the kuzhikatti round knife.",
    "expected_slugs": [
      "artifact-avaram-bark-pounding-pestles-soaking-clay-pits-and-leather-scraping-crescent-knives"
    ]
  },
  {
    "id": "LTH-07",
    "title": "Dharapuram on the Amaravati: Kongu Chola seat, santhai fairs and E.I. kip exports",
    "query": "What made Dharapuram on the south bank of the Amaravati river near Kangayam, a Kongu Chola seat and Hyder Ali Tipu garrison town on the Kongu peruvazhi, a hide centre with santhai cattle fairs, Amaravati-bank tanneries using kankar lime and E.I. kip exports recorded in the Coimbatore District Manual?",
    "expected_slugs": [
      "place-dharapuram-ancient-kongu-leather-tanning-and-cure-haven"
    ]
  },
  {
    "id": "LTH-08",
    "title": "Chakkiliyar Arunthathiyar fallen-stock rights, tolin tunnar and maniyam armourers",
    "query": "Who were the Chakkiliyar Arunthathiyar hereditary leatherworkers of Kongu who made kavalai buckets and flayed fallen stock for thanam grain shares, the tolin tunnar leather stitchers of Silappatikaram, and the chieftain armourer households paid in maniyam land grants?",
    "expected_slugs": [
      "institution-chakkiliyar-and-leather-artisan-guilds-and-chieftain-armourer-guilds"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 60 - Ancient Tamil Vegetable Leather Tanning, Avaram-Bark Chemistry & Military Leather Craft")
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
