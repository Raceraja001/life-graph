#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Monolithic Temple Chariot Woodcraft & Dynamic Steering Mechanics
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
        "id": "THR-01",
        "title": "Nail-Free Iluppai, Vengai & Teak Joinery of the 450-Ton Azhi-Thaer",
        "query": "Which structural engineering technology assembled a 450-ton multi-tiered temple car entirely without nails, choosing Madhuca longifolia Iluppai for load-bearing axles, Shorea robusta Vengai for the chassis beams and teak for the carved superstructure, joined by mortise-and-tenon, lap-keyed and hardwood dowel joints?",
        "expected_slugs": [
            "technology-monolithic-temple-chariot-joinery-and-structural-engineering"
        ]
    },
    {
        "id": "THR-02",
        "title": "Thaer-Sutruvor Wranglers Jamming Thirugu-Kal Wedges at Street Corners",
        "query": "What steering technology had a crew of master wranglers called Thaer-Sutruvor jam heavy tapered timber Thirugu-Kal wedge levers under the inner wheels to lock one side, while pullers hauled tangentially so the rigid-wheeled temple car pivoted around 90-degree street corners?",
        "expected_slugs": [
            "technology-chariot-turning-lever-mechanics-and-thirugu-kal-braking"
        ]
    },
    {
        "id": "THR-03",
        "title": "2.5-Metre Urul Disc Wheels, Wrought-Iron Tire Bands & Acchaani",
        "query": "What artifact is a 2.5 metre diameter solid Urul disc wheel with 1 metre tread built from dovetailed semicircular Iluppai timber segments, clamped by shrink-fitted wrought-iron tire bands and locked on a greased axle by a forged Acchaani linchpin?",
        "expected_slugs": [
            "artifact-segmented-solid-timber-chariot-disc-wheels-and-iron-linchpins"
        ]
    },
    {
        "id": "THR-04",
        "title": "300-Metre Braided Coir Vadam Gripped by Five Thousand Devotees",
        "query": "What artifact is a 300 metre long, 30 to 40 centimetre circumference multi-strand braided coconut coir Vadam towing cable with high tensile yield strength and dynamic elastic recoil, gripped simultaneously by over five thousand devotees, consecrated before the festival with its fibres kept as relics?",
        "expected_slugs": [
            "artifact-braided-coconut-coir-monumental-towing-ropes"
        ]
    },
    {
        "id": "THR-05",
        "title": "Yaw Torque, Friction Coefficients, Bearing Pressure & Tipping Stability",
        "query": "What physics concept calculates the yaw torque of rope tension about a locked-wheel pivot, static and dynamic friction coefficients of skidding timber wheels, ground bearing pressure in megapascals under each contact patch, wedge mechanical advantage, and centre-of-gravity stability against tipping of a rigid multi-axle chariot wheelbase?",
        "expected_slugs": [
            "concept-chariot-mechanical-turning-leverage-and-thirugu-kal-braking"
        ]
    },
    {
        "id": "THR-06",
        "title": "Upapitham & Adhisthanam Yali, Ashta-Dikpala and Puranic Carvings",
        "query": "What iconographic concept carved hundreds of Yali, Ashta-Dikpala guardians, Sangam heroic scenes and Puranic epic panels into the Upapitham and Adhisthanam wooden base tiers of a temple chariot following Silpa Sastra tala proportions, making it a mobile open-air museum?",
        "expected_slugs": [
            "concept-multi-tiered-mythological-wooden-frieze-iconography"
        ]
    },
    {
        "id": "THR-07",
        "title": "Caste Barriers Dissolving in Devotional Corvee Car Pulling",
        "query": "What anthropological concept describes caste and class hierarchies dissolving as every community shares the devotional corvee labour of the car festival, a civic ritual of collective solidarity, communitas and shared spiritual agency, along with historical struggles over who may touch the rope?",
        "expected_slugs": [
            "concept-communal-corvee-cohesion-and-civic-devotional-mass-towing-dynamics"
        ]
    },
    {
        "id": "THR-08",
        "title": "96-Foot Azhi-Thaer, Manuneethi Cholan's Bell of Justice & Woodcarving Ateliers",
        "query": "Which Kaveri delta town at lat 10.7760, lng 79.6350 is home to the world's largest functioning 96-foot temple car, celebrates the Chola king Manuneethi Cholan whose bell of justice was rung by a grieving cow, and houses South India's greatest chariot woodcarving ateliers?",
        "expected_slugs": [
            "place-thiruvarur-ancient-chola-azhi-thaer-woodcraft-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Monolithic Temple Chariot Woodcraft & Dynamic Steering Mechanics")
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
