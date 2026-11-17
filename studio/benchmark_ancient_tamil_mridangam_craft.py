#!/usr/bin/env python3
"""
Benchmark: Batch 61 - Ancient Tamil Thannumai & Mridangam Classical Percussion Craft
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
    "id": "MRD-01",
    "title": "Twin parabolic bore flares, waist ridge and strap bow-lathe kadaisal turning",
    "query": "How was a green jackwood log rough-hollowed with long-shanked augers and kudai uli gouges, shade-seasoned, and turned on a two-person strap bow lathe kadaisal into a mridangam kattai with twin near-parabolic inner bore flares from a central waist ridge and walls thinned to 12 to 18 mm?",
    "expected_slugs": [
      "technology-jackwood-barrel-hollowing-parabolic-inner-bore-and-lathe-turning-technology"
    ]
  },
  {
    "id": "MRD-02",
    "title": "Vettu thol annulus, chutti grass strips and rava dough on the thoppi",
    "query": "Describe the laminated valanthalai with a full inner goat skin under a ring-cut vettu thol annulus at the meettu rim separated by chutti grass strips, the goat and buffalo thoppi pressed with moist rava semolina dough for gumki, the 16-hole pinnal hoop and the wet rawhide vaar that shrinks on drying.",
    "expected_slugs": [
      "technology-dual-membrane-skin-tanning-valanthalai-thoppi-and-braided-rawhide-lacing"
    ]
  },
  {
    "id": "MRD-03",
    "title": "Puli-kattai tamarind wedge pegs and the granite sruti kal tuning stone",
    "query": "What are the puli-kattai aappu tamarind heartwood wedge pegs slid under thongs on folk mathalam like tabla gatta blocks, and the palm-sized river-stone sruti kal hammer striking the pinnal at 16 points, alongside a seamless 56 cm jackwood shell weighing 6 to 9 kg?",
    "expected_slugs": [
      "artifact-monolithic-jackwood-mridangam-shell-tamarind-tuning-pegs-and-stone-hammer"
    ]
  },
  {
    "id": "MRD-04",
    "title": "Spiral-cut buffalo varan thong, kittam slag paste layers and salangai bells",
    "query": "How is a 15 to 20 metre varan thong cut spirally from one buffalo rawhide, and how is kittam kittan ground iron slag kneaded with mashed boiled rice into karani applied in 10 to 20 stone-burnished layers, with brass ferrules, salangai jingles and gejje bells on procession drums?",
    "expected_slugs": [
      "artifact-braided-leather-varan-straps-iron-slag-karani-paste-and-brass-bell-accents"
    ]
  },
  {
    "id": "MRD-05",
    "title": "Raman's nine normal modes collapsing into five harmonics",
    "query": "Explain how C. V. Raman in Nature 1920 showed the loaded drum head's nine normal modes (0,1), (1,1), (2,1)+(0,2), (3,1)+(1,2), (4,1)+(2,2)+(0,3) give five harmonics instead of inharmonic Bessel zero ratios 1 : 1.59 : 2.14, and the Ramakrishna-Sondhi composite membrane density ratio.",
    "expected_slugs": [
      "concept-karani-soru-manganese-iron-oxide-boiled-rice-paste-acoustic-loading-physics"
    ]
  },
  {
    "id": "MRD-06",
    "title": "Vetchi, vanji and thumbai drums, thunangai dance and isaivu aesthetics",
    "query": "How did Sangam puram poetry use thannumai drums for vetchi cattle raids, vanji invasion and thumbai battle with thunangai and kuravai victory dances, while in koothu the drum kept tala with mathirai, kalam and eduppu under the isaivu ideal of following the song?",
    "expected_slugs": [
      "concept-sangam-thannumai-percussion-battlefield-and-dance-meter-aesthetics"
    ]
  },
  {
    "id": "MRD-07",
    "title": "Jackwood loss factor tan delta, sound velocity and radiation coefficient",
    "query": "What are the tonewood numbers of Artocarpus heterophyllus jackwood: density near 600 kg per cubic metre, modulus 10 to 12 GPa, sound velocity 4000 to 4300 m/s, radiation coefficient near 7, loss factor tan delta 0.008 to 0.012, and morin and artocarpin extractives resisting termites?",
    "expected_slugs": [
      "concept-jackwood-artocarpus-heterophyllus-acoustic-damping-and-resonance-densitometry"
    ]
  },
  {
    "id": "MRD-08",
    "title": "Lalgudi Thiruthavathurai, Saptharishishwarar temple and Lalgudi bani",
    "query": "Why is Lalgudi, ancient Thiruthavathurai on the north bank of the Kollidam near Uraiyur with the Saptharishishwarar temple, the lineage of Lalgudi Rama Iyer disciple of Tyagaraja and violinist Lalgudi G. Jayaraman, regarded as a Chola thannumai and mridangam haven?",
    "expected_slugs": [
      "place-lalgudi-ancient-chola-thannumai-and-mridangam-haven"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 61 - Ancient Tamil Thannumai & Mridangam Classical Percussion Craft")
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
