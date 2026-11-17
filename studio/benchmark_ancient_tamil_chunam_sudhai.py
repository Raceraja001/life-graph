#!/usr/bin/env python3
"""
Benchmark: Batch 59 - Ancient Tamil Chunam Seashell Calcination, Slaked-Lime Chemistry & Sudhai Stucco Iconography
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
    "id": "CHU-01",
    "title": "900 °C shell burn, +178 kJ/mol, 44% mass loss and portlandite platelet ageing",
    "query": "Crassostrea oyster and Anadara granosa blood-cockle shells layered with charcoal and coconut husk held near 900 °C for 18 to 30 hours, CaCO3 to CaO endothermic +178 kJ/mol with 44 percent mass loss, slaked in brick-lined pits and aged three to six months under a water blanket as portlandite platelets shrink from 10 micrometres to submicron",
    "expected_slugs": [
      "technology-traditional-chunam-seashell-calcination-and-slaked-lime-putty-technology"
    ]
  },
  {
    "id": "CHU-02",
    "title": "Fermented kadukkai-vellam gauging water and three-coat karadu modelling",
    "query": "Kadukkai and vellam jaggery decoction fermented in earthen jars 7 to 21 days as gauging water, figures modelled over brick or iron-rod armature bound with coir rope in a 1:3 karadu coat with chopped jute, a 1:2 middle coat and a 3 to 5 mm finishing skin of shell lime, marble dust and egg albumin burnished with stone",
    "expected_slugs": [
      "technology-sudhai-stucco-sculpture-jaggery-kadukkai-fermentation-and-lime-plastering-technology"
    ]
  },
  {
    "id": "CHU-03",
    "title": "Square-root-of-time carbonation front and Ostwald step rule",
    "query": "Diffusion-limited carbonation front advancing as x = k times root t, fastest at 50 to 70 percent relative humidity, amorphous calcium carbonate to metastable vaterite to calcite by the Ostwald step rule, 11.8 percent molar volume increase, phenolphthalein test for uncarbonated lime at the wall core",
    "expected_slugs": [
      "concept-carbonation-reaction-kinetics-and-crystal-growth-in-ancient-tamil-lime-mortar"
    ]
  },
  {
    "id": "CHU-04",
    "title": "Calcium saccharate, ellagitannin chelation and ovalbumin Bingham yield stress",
    "query": "Calcium saccharate calcium sucrate complexes from sucrose and Ca(OH)2, galloyl and catechol groups of chebulagic and chebulinic acid ellagitannins chelating Ca2+ and inhibiting calcite growth faces, ovalbumin egg albumin dispersant and air-entraining agent lowering Bingham yield stress",
    "expected_slugs": [
      "concept-organic-viscosity-modifiers-kadukkai-jaggery-and-egg-albumin-additive-chemistry"
    ]
  },
  {
    "id": "CHU-05",
    "title": "Uttama dasatala tala-mana and hara kuta-sala kudu kirtimukha vocabulary",
    "query": "Tala-mana proportional canon with face length as one tala, uttama dasatala ten-tala for major deities, navatala and astatala for attendants and dwarfish bhuta-ganas, hara parapet of kuta and sala pavilions, kudu nasi horseshoe dormers crowned by kirtimukha, makara-torana and corner Nandis on the griva",
    "expected_slugs": [
      "concept-sangam-and-medieval-architectural-stucco-relief-iconography-and-aesthetic-canons"
    ]
  },
  {
    "id": "CHU-06",
    "title": "Bullock sweep-arm granite edge-runner wheel and karandi trowels",
    "query": "Cylindrical brick shell kiln 2 to 3.5 metres internal diameter with four to eight arched draught openings drawn from the bottom eye, circular stone trough 5 to 8 metres across where a bullock on a timber sweep arm rolls a granite edge-runner wheel 1 to 1.5 metres in diameter, leaf-shaped iron karandi trowels and palingu burnishing pebbles",
    "expected_slugs": [
      "artifact-circular-shell-calcination-kilns-granite-edge-runner-lime-mortars-and-plastering-trowels"
    ]
  },
  {
    "id": "CHU-07",
    "title": "Sittannavasal lotus pond, Kailasanatha stucco and 1931 Thanjavur Chola frescoes",
    "query": "Stucco-coated sandstone vimana of the Pallava Kailasanatha temple Kanchipuram, Sittannavasal Jain lotus pond paintings on thin lime ground, and Chola murals in the Thanjavur Brihadisvara circumambulatory passage painted in true fresco and found by S. K. Govindaswami in 1931 beneath Nayak overpainting",
    "expected_slugs": [
      "artifact-ancient-sudhai-temple-sculptures-decorative-stucco-cornices-and-fresco-lime-bases"
    ]
  },
  {
    "id": "CHU-08",
    "title": "Kaliveli and Yedayanthittu shell beds shipped by Buckingham Canal",
    "query": "Kaliveli lagoon and Yedayanthittu backwater dredged subfossil clam and oyster shell beds feeding lime kilns at Eyilpattinam Sopatma, with country boats on the Buckingham Canal carrying bags of shell chunam north to Madras and south to Pondicherry",
    "expected_slugs": [
      "place-marakkanam-ancient-seashell-calcination-and-chunam-haven"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 59 - Ancient Tamil Chunam Seashell Calcination, Slaked-Lime Chemistry & Sudhai Stucco Iconography")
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
