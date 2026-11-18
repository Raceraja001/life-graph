#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Dindigul Handmade Iron Lock (Poottu) Multi-Lever Tumbler Mechanics,
Hand-Filed Brass Keys & Case-Hardened Shackle Metallurgy
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "DDL-01",
        "title": "Hand-Forged Mild-Steel Lock Casing & Multi-Lever Brass Tumbler Assembly",
        "query": "How do Dindigul locksmiths build a lock body and lever pack: scribing 1.5 to 4 mm mild-steel face plates from family achu templates, cutting them with a cold chisel, hammering the curved side wall around a former, riveting cold, and fitting a stack of sheet-brass or phosphor-bronze levers on a pivot pin, each with a filed gate at its own height, a belly and a flat spring, so the bolt stump passes only when all gates align, with false gates (poli vaasal) and serrated slots against picking?",
        "expected_slugs": ["technology-hand-forged-mild-steel-lock-casing-and-multi-lever-brass-tumbler-assembly"],
    },
    {
        "id": "DDL-02",
        "title": "Case-Hardened Shackle Bending & Hand-Filed Warded Key Cutting",
        "query": "What is the procedure for making a Dindigul padlock shackle and key: bending mild-steel rod into a parallel-legged U around a mandrel, filing heel and toe notches before pack carburising it in a sealed pot of charcoal, burnt leather and bone at red heat and quenching in brine, and cutting a brass thiravukol by soot-blackening the bit and filing lever steps and ward slots with warding files until it turns in its own lock only?",
        "expected_slugs": ["technology-case-hardened-shackle-bending-and-hand-filed-warded-key-cutting"],
    },
    {
        "id": "DDL-03",
        "title": "Dindigul Heavy Mankaatu Poottu Padlocks & Hand-Filed Brass Keys",
        "query": "What types of finished padlocks does Dindigul sell under its 2019 Geographical Indication: the mango-shaped maangaai or mankaatu poottu up to 25 cm and several kilograms for temple strong-rooms, door locks, beero almirah locks, trick locks with hidden keyholes, mani bell alarm locks, jail locks and two-keyhole temple bhandaram treasury locks for joint custody, each with long non-interchangeable brass keys?",
        "expected_slugs": ["artifact-dindigul-heavy-mankaatu-poottu-padlocks-and-hand-filed-brass-keys"],
    },
    {
        "id": "DDL-04",
        "title": "Locksmith Bench Vises, Curved Bastard Files & Iron Piercing Saws",
        "query": "Which hand tools fill a Dindigul lock workshop: a hardwood bench with a cast-iron or leg vise (pidi) with brass jaw covers, aram files graded bastard, second cut and smooth in half-round, rat-tail, warding and needle shapes kept apart for brass and steel, a deep-frame piercing saw threaded through drilled holes, bow and breast drills, a charcoal ulai forge, anvil, kurradu tongs and uli chisels?",
        "expected_slugs": ["artifact-locksmith-bench-vises-curved-bastard-files-and-iron-piercing-saws"],
    },
    {
        "id": "DDL-05",
        "title": "Shear-Line Combinatorial Keying Physics & Case-Hardened Interstitial Metallurgy",
        "query": "What is the physics of a lever lock's gate line compared with a pin-tumbler shear line, how do key combinations scale as k to the power n with lever count and maximum adjacent cut rules, why do false gates trap a tensioned stump, and how does interstitial carbon diffusing into austenite with case depth proportional to the square root of time, then quenched to martensite, give a hard skin over a tough low-carbon core?",
        "expected_slugs": ["concept-shear-line-combinatorial-keying-physics-and-case-hardened-interstitial-metallurgy"],
    },
    {
        "id": "DDL-06",
        "title": "Dindigul: Ancient Pandya Country Locksmith Haven of the Rock Fort",
        "query": "Which district headquarters town at lat 10.3600 lng 77.9700, between Madurai and Tiruchirappalli at the foot of the thindu-kal pillow rock crowned by the Malaikottai fort, in old Pandya country of the Kodaganar basin between the Sirumalai and Palani hills, home of the Abirami Amman and Kottai Mariamman temples, is famous across South India for hand-made locks?",
        "expected_slugs": ["place-dindigul-ancient-pandya-locksmith-haven"],
    },
    {
        "id": "DDL-07",
        "title": "Dindigul Traditional Lock Workers' Guilds, Co-operatives & Iron Hardware Mandis",
        "query": "How is the Dindigul lock trade organised economically: household workshops with apprentices advancing to key fitting, street clusters and workers' associations bargaining piece rates with traders, the lock workers' industrial co-operative society buying mild steel and brass in bulk and taking orders from jails, banks and HR&CE temples, the iron, brass, file and charcoal dealers of the hardware bazaar, and competition from Aligarh machine-made locks?",
        "expected_slugs": ["institution-dindigul-traditional-lock-workers-guilds-and-iron-hardware-mandis"],
    },
    {
        "id": "DDL-08",
        "title": "Epigraphical & Colonial Military Records on Dindigul Fort, Armouries and Iron Safes",
        "query": "Which written sources document Dindigul's fort, armouries, treasuries and lock and safe industry: temple inscriptions on bhandaram and srikaryam officials, Mackenzie Manuscripts and palayam kaifiyats, Madras Military Consultations and ordnance returns on the 1792 garrison, Nelson's Madura Country manual of 1868 and Francis's 1906 Madura District Gazetteer on iron safes and strong boxes, and what do they fail to say about lock-makers?",
        "expected_slugs": ["text-epigraphical-and-colonial-military-records-on-dindigul-fort-armories-and-iron-safes"],
    },
]


def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]


def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Dindigul Handmade Iron Locks, Multi-Lever Tumblers, Brass Keys & Case-Hardened Shackles")
    print(f"Model: {MODEL_NAME} | Dimension: 1024 | Total Queries: {len(BENCHMARK_QUERIES)}")
    print("=" * 80)

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    passed = 0
    total = len(BENCHMARK_QUERIES)

    for item in BENCHMARK_QUERIES:
        qid = item["id"]
        expected = item["expected_slugs"]

        q_emb = get_embedding(item["query"])
        cur.execute("""
            SELECT node_slug, 1 - (embedding <=> %s::vector) AS sim
            FROM rag_chunks
            ORDER BY embedding <=> %s::vector
            LIMIT 5;
        """, (q_emb, q_emb))
        rows = cur.fetchall()

        top_match = rows[0][0] if rows else "NONE"
        top_sim = rows[0][1] if rows else 0.0

        matched = False
        for rank, (r_slug, _) in enumerate(rows):
            if r_slug in expected:
                matched = True
                status = "PASS" if rank == 0 else f"RANK-{rank+1}"
                print(f"[{qid}] {status} | Top: {top_match} ({top_sim:.4f}) | Expected: {expected}")
                if rank == 0:
                    passed += 1
                break
        if not matched:
            print(f"[{qid}] FAIL | Top: {top_match} ({top_sim:.4f}) | Expected: {expected}")

    cur.close()
    conn.close()

    print("=" * 80)
    acc = (passed / total) * 100
    print(f"Results: {passed}/{total} passed Top-1 ({acc:.1f}%)")
    print("=" * 80)
    if acc < 100.0:
        sys.exit(1)


if __name__ == "__main__":
    main()
