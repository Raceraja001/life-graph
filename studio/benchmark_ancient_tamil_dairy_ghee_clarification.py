#!/usr/bin/env python3
"""
Benchmark: Batch 62 - Ancient Tamil Butter Churning, Curd Fermentation & Aromatic Ghee Clarification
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
    "id": "MTH-01",
    "title": "Alternating two-way thaambu pulling, MFGM rupture and O/W to W/O phase inversion",
    "query": "How does pulling a cord wound round the shank of a vertical mathu staff alternately with each hand, a bidirectional reciprocating rotation of 100 to 150 reversals a minute, shear the curd so the milk fat globule membrane ruptures, butter grains form by partial coalescence and the oil-in-water emulsion phase-inverts into a water-in-oil butter matrix?",
    "expected_slugs": [
      "technology-mathu-two-way-rope-churning-and-fat-globule-phase-inversion-technology"
    ]
  },
  {
    "id": "MTH-02",
    "title": "Crackling plateau, kasadu browning and Moringa leaf antioxidant tempering",
    "query": "Why do Tamil cooks simmering butter in nei kaachuthal wait for the 100 C crackling to fall silent and the kasadu solids to brown, then throw fresh murungai drumstick leaves into the hot ghee so quercetin and chlorogenic acid polyphenols retard lipid peroxidation and lower peroxide value?",
    "expected_slugs": [
      "technology-slow-pot-nei-kaachuthal-drumstick-leaf-tempering-and-ghee-clarification-technology"
    ]
  },
  {
    "id": "MTH-03",
    "title": "Vengai hardwood mathup-pal star head, Z-twisted S-plied cords and uri slings",
    "query": "Describe the 75 to 110 cm vengai Pterocarpus marsupium or karungali hardwood churn staff with its four-fluted mathup-pal star head, the Z-twisted S-plied coir and kathazhai fibre churning cords with knotted hand-grips, kuyavar unglazed thazhi pots, and uri rope cradles hanging butter pots from the rafters.",
    "expected_slugs": [
      "artifact-four-fluted-hardwood-mathu-churn-staff-twisted-thaambu-ropes-and-earthen-thayir-pots"
    ]
  },
  {
    "id": "MTH-04",
    "title": "Jalli karandi skimmers, vengalam kinnam and Martaban glazed bharani jars",
    "query": "What are the bell-metal vengalam nei kinnam ghee bowls, perforated jalli karandi skimming ladles with 2 to 3 mm holes, and lidded glazed Martaban stoneware bharani jars sealed with cloth and wax in a nei arai store-room?",
    "expected_slugs": [
      "artifact-bronze-nei-kinnam-perforated-skimming-ladles-and-glazed-storage-bharani"
    ]
  },
  {
    "id": "MTH-05",
    "title": "Urai back-slopping, Leuconostoc diacetyl and casein isoelectric gelation",
    "query": "Explain the urai back-slopping starter with Lactococcus lactis, Lactobacillus bulgaricus and Leuconostoc mesenteroides making diacetyl from citrate, the terracotta pot micro-pore biofilm, Gompertz lag-exponential growth and pH falling from 6.6 to the casein isoelectric point 4.6 in 6 to 10 hours.",
    "expected_slugs": [
      "concept-lactic-acid-bacterial-symbiosis-and-ambient-pot-curd-fermentation-kinetics"
    ]
  },
  {
    "id": "MTH-06",
    "title": "Alpha, beta-prime and beta polymorphs and sandy manal nei granules",
    "query": "Why does slowly cooled ghee become sandy manal nei: high-melting PPP and POP triacylglycerols forming beta-prime orthorhombic spherulites that transform to beta triclinic granules of 0.2 to 1 mm, versus alpha hexagonal crystals from fast cooling, with Ostwald ripening and X-ray short spacings 4.2, 3.8 and 4.6 angstrom?",
    "expected_slugs": [
      "concept-granular-crystallization-triglyceride-polymorphism-and-manal-nei-texture-physics"
    ]
  },
  {
    "id": "MTH-07",
    "title": "Saavaa moovaa peraadu, manradi trustee and one uzhakku of ghee daily",
    "query": "How did a temple perpetual-lamp endowment of 96 sheep or 32 cows, the saavaa moovaa peraadu deathless unaging cattle, get entrusted to a manradi shepherd and an ayarpadi herder collective with pinaiyaal sureties, delivering one uzhakku of ghee a day by the Adavallan measure as long as sun and moon endure?",
    "expected_slugs": [
      "institution-ayarpadi-pastoral-cooperatives-and-temple-nondha-vilakku-perpetual-lamp-endowments"
    ]
  },
  {
    "id": "MTH-08",
    "title": "Kovalur, Malaiyaman Kari and the Mudhal Alvars' ghee-lamp verses",
    "query": "Why is Thirukkovilur, ancient Kovalur on the Thenpennai river, seat of Malaiyaman Thirumudi Kari, with Kapilar Kundru and the Ulagalantha Perumal temple where Poigai, Bhutham and Pey Alvars sang of the earth as lamp-bowl and the ocean as ghee, called a mullai dairy and ghee haven?",
    "expected_slugs": [
      "place-thirukkovilur-ancient-mullai-dairy-and-ghee-haven"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 62 - Ancient Tamil Butter Churning, Curd Fermentation & Aromatic Ghee Clarification")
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
