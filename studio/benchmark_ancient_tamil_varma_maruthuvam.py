#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Varma Maruthuvam, Pressure Point Therapeutics & Traditional Bone-Setting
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
        "id": "VRM-01",
        "title": "Kaala-Pramanam Naazhigai Window, Thattu-Adangal & Thadavu-Murai Revival",
        "query": "Which resuscitation technology revives a person collapsed by a blow to a Varma-Pulli, with locked jaw, eyes rolled upward and stalled breathing, by pressing Adangal unlocking points, Thattu-Adangal palm tapping on the back, crown and sternum, and Thadavu-Murai stroking massage, all within the Kaala-Pramanam rescue time-limit counted in naazhigai?",
        "expected_slugs": [
            "technology-varma-pulli-manipulation-adangal-revival-and-trauma-resuscitation"
        ]
    },
    {
        "id": "VRM-02",
        "title": "Traction Reduction, Mungil-Pattai Splints & Egg-White Pirandai Cast",
        "query": "How did the Murivu Vaidyar bone-setter reduce a broken limb by manual traction, immobilise it with flexible Mungil-Pattai bamboo splints, and wrap it in starched cotton strips soaked in beaten raw egg-white with ground Pirandai, Murungai bark paste and lime that dries into a hard cast renewed every few days?",
        "expected_slugs": [
            "technology-traditional-murivu-kattu-bone-setting-bamboo-splinting-and-herbal-poulticing"
        ]
    },
    {
        "id": "VRM-03",
        "title": "Planed River-Bamboo Slats, Khadi Bandages & Horn Varma-Kuchi Rods",
        "query": "What objects make up the Varma Asan's kit: smooth planed river-bamboo slats shaved to the contour of forearm and shin, rolls of unbleached handspun khadi cotton bandage, and lathe-turned buffalo-horn or rosewood Varma-Kuchi pressure rods with blunt tips for pinpoint stimulation of deep fascia?",
        "expected_slugs": [
            "artifact-bamboo-fracture-splints-herbal-poultice-cloths-and-varma-pressure-rods"
        ]
    },
    {
        "id": "VRM-04",
        "title": "Sesame Oil Murivu Thailam with Castor Root, Kungiliyam & Mezhugu Padham",
        "query": "Which medicated fracture oil is made by boiling gingelly sesame oil with fresh Pirandai juice, turmeric, shallots, castor root and Kungiliyam dammar or Guggulu resin until the residue rolls like wax (mezhugu padham), then rubbed warm over dislocated joints, sprained tendons and bone hematoma?",
        "expected_slugs": [
            "artifact-cissus-quadrangularis-pirandai-ointments-and-medicated-murivu-thailam"
        ]
    },
    {
        "id": "VRM-05",
        "title": "12 Paduvarmam, 96 Thoduvarmam, Neurovascular Bundles & Prana Vayu Nadis",
        "query": "What anatomical concept divides the 108 Varma loci into 12 lethal Paduvarmam and 96 minor Thoduvarmam, correlating them with neurovascular bundles, peripheral nerve trunks and myofascial trigger nodes along the Nadi channels where Prana Vayu and the Dasa Vayu flow?",
        "expected_slugs": [
            "concept-108-vital-varma-loci-neuro-fascial-junctions-and-pranic-flow-dynamics"
        ]
    },
    {
        "id": "VRM-06",
        "title": "Ketosteroids, Beta-Sitosterol, Alkaline Phosphatase & Type-I Collagen",
        "query": "How do the phytogenic anabolic ketosteroids, beta-sitosterol, quercetin and calcium phosphate salts of Cissus quadrangularis stimulate osteoblast proliferation, raise alkaline phosphatase activity and type-I collagen cross-linking in the fracture callus, halving bone union time?",
        "expected_slugs": [
            "concept-cissus-quadrangularis-anabolic-ketosteroid-osteogenesis-and-collagen-synthesis"
        ]
    },
    {
        "id": "VRM-07",
        "title": "Purananuru Silk-Thread Stitching, Neem Leaves & White Mustard Smoke",
        "query": "Which Sangam epistemology of war-wound care is recorded in Purananuru and Pathitruppathu verses of sword gashes on a hero's chest stitched with needle and white silk thread, neem leaves hung and white mustard burnt to guard the wounded warrior, and cuts coated with neem and turmeric paste?",
        "expected_slugs": [
            "concept-sangam-warrior-rehabilitation-and-martial-trauma-healing-epistemology"
        ]
    },
    {
        "id": "VRM-08",
        "title": "Marunthuvazh Malai, Agastheeswaram & Land's End of the Western Ghats",
        "query": "Which southern-tip place at lat 8.0883 lng 77.5385, where the Western Ghats end at the Marunthuvazh Malai medicine hill near Agastheeswaram, was the Ay country of the Velir chieftains and the homeland of Sage Agastya's Siddha revelations and Varma healing?",
        "expected_slugs": [
            "place-kanyakumari-ancient-ay-country-varma-maruthuvam-and-martial-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Varma Maruthuvam, Pressure Point Therapeutics & Traditional Bone-Setting")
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

        matched = False
        top_match = rows[0][0] if rows else "NONE"
        top_sim = rows[0][1] if rows else 0.0

        for rank, (r_slug, r_sim) in enumerate(rows):
            if r_slug in expected:
                matched = True
                status = "PASS" if rank == 0 else f"RANK-{rank+1}"
                print(f"[{qid}] {status} | Top: {top_match} ({top_sim:.4f}) | Expected: {expected}")
                if rank == 0:
                    passed += 1
                break
        if not matched:
            print(f"[{qid}] FAIL | Top: {top_match} ({top_sim:.4f}) | Expected: {expected}")

    print("=" * 80)
    acc = (passed / total) * 100
    print(f"Results: {passed}/{total} passed Top-1 ({acc:.1f}%)")
    print("=" * 80)
    if acc < 100.0:
        sys.exit(1)

if __name__ == "__main__":
    main()
