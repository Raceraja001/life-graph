#!/usr/bin/env python3
"""
Benchmark: Batch 60 - Ancient Tamil Palmyra Sap Fermentation, Neera Preservation & Toddy Tapping Agroecology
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
    "id": "TOD-01",
    "title": "Leuconostoc dextran phase, Schizosaccharomyces pombe and Luedeking-Piret kinetics",
    "query": "Heterofermentative Leuconostoc mesenteroides dextran slime dominating the first hours of palmyra kallu, followed by Saccharomyces cerevisiae and fission yeast Schizosaccharomyces pombe reaching 10^8 cells/mL and 4 to 6 percent ABV, modelled by Monod and Luedeking-Piret kinetics before Acetobacter souring to pulikkal",
    "expected_slugs": [
      "technology-kallu-palmyra-sap-fermentation-wild-yeast-and-lactic-acid-kinetics"
    ]
  },
  {
    "id": "TOD-02",
    "title": "Ca(OH)2 pH 12.4 slurry, invertase arrest and 118-120 °C copper kopparai strike point",
    "query": "Saturated Ca(OH)2 slurry of pH 12.4 smeared inside the kalayam keeping pathaneer neera above pH 8 so invertase is inactive, then copper or iron kopparai boiling with castor oil anti-foaming to a 118 to 120 degree Celsius strike point, 7 to 8 litres of neera per kilogram of panai-vellam",
    "expected_slugs": [
      "technology-slaked-lime-pot-coating-pathaneer-neera-preservation-and-panai-vellam-boiling"
    ]
  },
  {
    "id": "TOD-03",
    "title": "Callose sieve-plate sealing, P-protein plugging and van 't Hoff turgor",
    "query": "Wound response of a bruised dioecious Borassus spadix, Munch pressure flow under van 't Hoff osmotic turgor, P-protein plugging and callose beta-1,3 glucan deposition on sieve plates removed by shaving a 1 to 2 mm slice twice a day",
    "expected_slugs": [
      "concept-inflorescence-bruising-osmotic-pressure-and-sap-exudation-biochemistry"
    ]
  },
  {
    "id": "TOD-04",
    "title": "Avvaiyar's Purananuru 235 lament for Atiyaman Neduman Anji",
    "query": "Avvaiyar mourning Atiyaman Neduman Anji of Takadur: if he got a little toddy he gave it to us, if he got much he drank gladly while we sang; vallal generosity, vetci cattle raid toddy for maravar warriors and hero-stone offerings",
    "expected_slugs": [
      "concept-sangam-chieftain-feasting-warrior-morale-and-toddy-hospitality-aesthetics"
    ]
  },
  {
    "id": "TOD-05",
    "title": "Ghyben-Herzberg freshwater lens and adventitious root column",
    "query": "Palm with no true taproot whose adventitious root column descends ten metres to a freshwater lens on seawater, the Ghyben-Herzberg 1:40 interface ratio, dune stabilisation and 80 to 100 years of yield without irrigation",
    "expected_slugs": [
      "concept-palmyra-agroecology-drought-resilience-and-arid-zone-groundwater-hydrology"
    ]
  },
  {
    "id": "TOD-06",
    "title": "Tamarind idukki tongs, figure-eight foot loop and plaited olai-kudai bucket",
    "query": "Hinged tamarind-wood idukki bruising tongs 45 cm long, curved palai-arival tapping knife in a waist sheath, plaited palmyra-leaflet olai-kudai bucket waterproofed with beeswax, and a figure-eight fibre foot loop binding the ankles to frog-hop up the trunk",
    "expected_slugs": [
      "artifact-plaited-palmyra-sap-buckets-inflorescence-bruising-tongs-and-tree-climbing-loops"
    ]
  },
  {
    "id": "TOD-07",
    "title": "Kadaladi taluk palmyra belt between Gundar, Vaippar and Valinokkam",
    "query": "Self-sown palmyra stands of Kadaladi taluk on the Gulf of Mannar between the Gundar and Vaippar river mouths, brackish wells, Valinokkam salt pans and karisal black cotton soil",
    "expected_slugs": [
      "place-sayalgudi-ancient-pandya-palmyra-grove-and-toddy-haven"
    ]
  },
  {
    "id": "TOD-08",
    "title": "Izhampootchi levy, Sethupati renters and Madras Abkari Act 1886 tree-tax",
    "query": "Izhampootchi levy on Izhavar toddy-drawers in Chola inscriptions, Nayak and Sethupati renters farming toddy dues, and the Madras Abkari Act of 1886 tree-tax marking each tapped palm per half-year with auctioned toddy shops",
    "expected_slugs": [
      "institution-chanar-and-inflorescence-tapper-guilds-and-royal-toddy-excise-boards"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 60 - Ancient Tamil Palmyra Sap Fermentation, Neera Preservation & Toddy Tapping Agroecology")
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
