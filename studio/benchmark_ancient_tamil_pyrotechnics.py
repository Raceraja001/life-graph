#!/usr/bin/env python3
"""
Benchmark: Batch 61 - Ancient Tamil Saltpetre Extraction, Sulfur Sublimation, Charcoal Calcination & Temple Festival Pyrotechnics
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
    "id": "VED-01",
    "title": "Wood-ash potash double decomposition and kalmi shora recrystallization",
    "query": "Nitre-earth lixiviation liquor run through palmyra and tamarind wood ash so that Ca(NO3)2 + K2CO3 -> 2 KNO3 + CaCO3, common salt raked from the hot brine, then KNO3 solubility falling from 246 g to 13 g per 100 mL on cooling to give kacha shora needles re-crystallised into kalmi shora",
    "expected_slugs": [
      "technology-alkaline-earth-leaching-potassium-nitrate-crystallization-and-vediyuppu-refining"
    ]
  },
  {
    "id": "VED-02",
    "title": "Flowers of sulfur by inverted-pot sublimation and erukku charcoal",
    "query": "Crude gandhakam sublimed at 444.6 degrees Celsius in a luted earthen pot with an inverted receiver pot condensing pale yellow flowers of sulfur, and smothered pit-burned light porous charcoal from Calotropis procera erukku and Adhatoda vasica adathodai stems",
    "expected_slugs": [
      "technology-sulfur-sublimation-charcoal-calcination-and-black-powder-pyrotechnic-compounding"
    ]
  },
  {
    "id": "VED-03",
    "title": "Coir-bunged aarai vats, tunnel-hearth koparai and kuzhal-kol ramming rods",
    "query": "90 cm terracotta aarai vats with a coir-plugged bung-hole, split bamboo false bottom and paddy straw filter bed over a sunken receiving pot, 1.5 m riveted copper and cast-iron koparai over a long tunnel hearth, earthen thattu cooling trays, and turned tamarind conical formers with kuzhal-kol ramming rods",
    "expected_slugs": [
      "artifact-terracotta-leaching-vats-cast-iron-evaporation-koparai-and-conical-cartridge-molds"
    ]
  },
  {
    "id": "VED-04",
    "title": "Olai-vedi palm-leaf triangles, whistling vana-vedi and iron-filing mathappu",
    "query": "Meal powder folded into a tied triangle of dried palmyra olai leaf, whistling vana-vedi paper rocket on a bamboo guide stick with a hollow conical bore, thooranam cracker garland strung across the temple street, and mathappu sparklers dipped in paste with steel filings throwing branching sparks",
    "expected_slugs": [
      "artifact-paper-and-palm-leaf-cased-thooranam-aerial-burst-cylinders-and-mathappu-torches"
    ]
  },
  {
    "id": "VED-05",
    "title": "Subsonic deflagration, Vieille's law and Friedlander N-wave overpressure",
    "query": "Low explosive deflagration with a subsonic flame front, 2 KNO3 + S + 3 C -> K2S + N2 + 3 CO2 at about 2000 degrees, burning rate r = a P^n under Vieille's law so confinement decides, case rupture launching a Friedlander N-wave blast of 130 to 150 decibels",
    "expected_slugs": [
      "concept-potassium-nitrate-stoichiometric-deflagration-rapid-gas-expansion-and-shockwave-acoustics"
    ]
  },
  {
    "id": "VED-06",
    "title": "Nitrosomonas and Nitrobacter in cattle-pen vertisol and capillary efflorescence",
    "query": "Urease hydrolysis of urea in cattle pen thozhuvam floors, chemolithoautotrophic Nitrosomonas oxidising ammonium to nitrite and Nitrobacter oxidising nitrite to nitrate in kankar-buffered montmorillonite vertisol, and capillary rise leaving a white uvar-mann efflorescence crust",
    "expected_slugs": [
      "concept-semi-arid-karisal-black-soil-microbial-nitrification-and-saltpetre-efflorescence"
    ]
  },
  {
    "id": "VED-07",
    "title": "Bogar Ezhayiram, Yacobu Chunnam and Ramadevar's vediyuppu suddhi",
    "query": "Bogar Ezhayiram composed on the Palani hills and Yacobu Vaidhya Kaviyam and Yacobu Chunnam of Ramadevar who went to Mecca, listing vediyuppu, induppu and navacharam among the uppu salts with suddhi purification and vediyuppu chunnam calcination alongside rasam mercury",
    "expected_slugs": [
      "text-siddha-alchemical-yacobu-and-bogar-treatises-and-pandya-epigraphs-on-vediyuppu-and-gunpowder"
    ]
  },
  {
    "id": "VED-08",
    "title": "Sattur on the Vaippar between Kovilpatti and Virudhunagar",
    "query": "Town on the north bank of the Vaippar river at 9.3667 N 77.9333 E on the Madurai to Tirunelveli trunk road between Kovilpatti and Virudhunagar, 25 km south-east of Sivakasi, Sattur karasev, Irukkangudi Mariamman and the safety-match and fireworks belt",
    "expected_slugs": [
      "place-sattur-ancient-pandya-saltpetre-and-pyrotechnic-haven"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 61 - Ancient Tamil Saltpetre Extraction, Sulfur Sublimation, Charcoal Calcination & Temple Festival Pyrotechnics")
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
