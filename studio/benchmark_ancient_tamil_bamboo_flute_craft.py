#!/usr/bin/env python3
"""
Benchmark: Batch 62 - Ancient Tamil Bamboo Transverse Flute Craft (Pullanguzhal / Vangiyam), Viralkadai Hole Tuning & Overblowing Acoustic Physics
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
    "id": "KZH-01",
    "title": "Oil-soaked shade-dried pen moongil culm bored with red-hot tapered iron",
    "query": "How is mature pen moongil female bamboo with a narrow lumen cut in the cold months, soaked in gingelly or punnai oil and shade-dried to prevent shrinkage splitting, then a red-hot tapered iron rod pushed through the node diaphragms to burn a clean cylindrical flute bore?",
    "expected_slugs": [
      "technology-hill-bamboo-culm-seasoning-bore-piercing-and-hot-iron-hole-burning-technology"
    ]
  },
  {
    "id": "KZH-02",
    "title": "20 viralkadai flute, muthirai at 2 viralkadai, seven holes at 1 viralkadai",
    "query": "Flute layout of 20 viralkadai total length, the muthirai blowhole 2 viralkadai from the closed end, a 1 viralkadai pause and seven finger holes at uniform 1 viralkadai intervals sounding kural, thutham, kaikkilai, uzhai, ili, vilari, tharam with 22 alagu.",
    "expected_slugs": [
      "technology-silappadikaram-viralkadai-hole-spacing-and-heptatonic-pann-tuning-technology"
    ]
  },
  {
    "id": "KZH-03",
    "title": "Embouchure cork stopper, silk whipping and cloth flute sheaths",
    "query": "Finished pullanguzhal with a beeswax and cork embouchure stopper plug above the blowhole, silk thread whipping and brass ferrules against cracking, graded flute sets carried in rolled cotton or silk cloth travel sheaths, wiping condensation and re-oiling the bore.",
    "expected_slugs": [
      "artifact-seasoned-female-bamboo-pullanguzhal-embouchure-cork-and-cloth-travel-sheaths"
    ]
  },
  {
    "id": "KZH-04",
    "title": "Graded iron boring rods, kumutti brazier, bellows and notched viralkadai gauge",
    "query": "Flute maker's workshop kit: graded set of tapered wrought-iron boring rods, stepped-diameter hole-burning irons and rat-tail files, kumutti charcoal brazier with goatskin bellows, and a notched viralkadai measuring strip gauge with a master reference flute.",
    "expected_slugs": [
      "artifact-tapered-iron-boring-rods-braziers-and-viralkadai-calibrated-tuning-gauges"
    ]
  },
  {
    "id": "KZH-05",
    "title": "Planar jet sinuous instability, labium vortex shedding and Strouhal lock",
    "query": "Thin planar air jet from the lips crossing a 4-8 mm jet length to the labium edge, sinuous jet instability and alternating vortex shedding, edge-tone feedback locking at half-period transit time (Strouhal number), and lip coverage of the blowhole as a Helmholtz neck end correction.",
    "expected_slugs": [
      "concept-air-jet-edge-vortex-fluid-dynamics-and-helmholtz-embouchure-resonance"
    ]
  },
  {
    "id": "KZH-06",
    "title": "Open-open cylinder harmonic series f_n = n c / 2L, octave and twelfth overblowing",
    "query": "Open-open cylinder with pressure nodes at both ends giving the complete harmonic series f_n = n c / 2 L_eff with 0.6 radius end correction, tone-hole lattice cutoff, and overblowing to the octave and twelfth in the melivu, samam and valivu registers.",
    "expected_slugs": [
      "concept-cylindrical-pipe-standing-wave-acoustics-and-overblowing-harmonic-physics"
    ]
  },
  {
    "id": "KZH-07",
    "title": "Kuzhal vazhi ninrathu yazhe: the yazh follows the flute",
    "query": "Meaning of kuzhal vazhi ninrathu yazhe, yazh vazhi thannumai: why the yazh tunes to the fixed pitch of the flute and the drums follow, melodic primacy of the aerophone, vattappalai modal rotation and inai kilai pagai natpu consonances.",
    "expected_slugs": [
      "concept-sangam-kuzhal-vazhi-yazh-aerophone-melodic-primacy-and-modal-aesthetics"
    ]
  },
  {
    "id": "KZH-08",
    "title": "Sathyamangalam on the Bhavani, Thalavadi bamboo and Dimbam pass trade",
    "query": "Sathyamangalam on the Bhavani river in Erode, Kongu country, with Bannari foothills and Thalavadi plateau bamboo forests, Irula and Sholaga hill communities, and the Dimbam and Gajalhatti pass trade route to the Mysore plateau.",
    "expected_slugs": [
      "place-sathyamangalam-ancient-kongu-bamboo-flute-and-vangiyam-haven"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 62 - Ancient Tamil Bamboo Transverse Flute Craft (Pullanguzhal / Vangiyam), Viralkadai Hole Tuning & Overblowing Acoustic Physics")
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
