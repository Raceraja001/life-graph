#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Swamimalai Sacred Bell-Metal Bronze Cymbal (Jalra / Thalam)
High-Tin Lost-Wax Casting & Acoustic Tuning
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "SMC-01",
        "title": "High-Tin Bell-Metal Alloying & Lost-Wax Disc Mold Casting",
        "query": "How are Swamimalai thalam cymbals cast: weighing 78 parts copper to 22 parts tin, melting copper in a moosai crucible and adding tin last under charcoal, pressing a beeswax and kungiliyam wax disc with a boss and cord-hole pin, investing it in Cauvery silt clay coats, pouring into the red-hot mold, then reheating the casting to dull cherry red and quenching it edge-first in water?",
        "expected_slugs": ["technology-high-tin-bell-metal-alloying-and-lost-wax-disc-mold-casting"],
    },
    {
        "id": "SMC-02",
        "title": "Hammer Planishing, Lathe Turning & Frequency Tuning of Cymbals",
        "query": "After quenching, how does a Swamimalai craftsman give a pair of thalam cymbals their voice: cold hammer planishing over a stone stake in concentric rings, centering the disc on a lac chuck of a bow lathe, turning off the black scale to golden metal, and tuning the pair by ear by thinning the rim to lower the pitch or trimming the diameter to raise it so the pair beats slightly?",
        "expected_slugs": ["technology-hammer-planishing-lathe-turning-and-frequency-tuning-of-cymbals"],
    },
    {
        "id": "SMC-03",
        "title": "Swamimalai Resonant Bronze Thalam Cymbals & Braided Silk Cords",
        "query": "What kinds of hand cymbals does Swamimalai make, small cupped kaithalam for Odhuvars, heavy nattuvanga thalam for the dance master, large flat jalra for bhajans and pooja thalam, what are the boss, brim and rim, how are open ching and damped chak strokes played, and how are the pair joined by braided red or yellow silk cords knotted inside the cup?",
        "expected_slugs": ["artifact-swamimalai-resonant-bronze-thalam-cymbals-and-braided-silk-cords"],
    },
    {
        "id": "SMC-04",
        "title": "Charnockite Planishing Stakes, Iron Turning Chisels & Tuning Anvils",
        "query": "What tools are in a Swamimalai cymbal finishing workshop: domed, flat and cupped charnockite stone stakes brought from upland quarries because the delta has no rock, polished small planishing hammers, the kadaisal bow lathe with a lac chuck, forged iron hooked scrapers and parting chisels, a horn anvil and striking rod to test single cymbals, and dividers to match a pair?",
        "expected_slugs": ["artifact-charnockite-planishing-stakes-iron-turning-chisels-and-tuning-anvils"],
    },
    {
        "id": "SMC-05",
        "title": "Beta-Phase High-Tin Bronze Damping Mechanics & Harmonic Overtones",
        "query": "Why does quenched 22% tin bronze ring while slowly cooled metal is brittle: the alpha, beta and delta phases and beta-prime martensite, low internal friction and high Q, cymbal plate modes with nodal diameters and circles where frequency scales with thickness over radius squared, inharmonic overtones, hammer dents splitting modes into shimmer, and beating between a slightly detuned pair?",
        "expected_slugs": ["concept-beta-phase-high-tin-bronze-damping-mechanics-and-harmonic-overtones"],
    },
    {
        "id": "SMC-06",
        "title": "Swamimalai Cauvery Fine Silt Clay & Chola Temple Ritual Acoustics Terroir",
        "query": "What gives Swamimalai cymbals their sense of place: fine vandal silt clay dug from the Cauvery bed after the floods, plastic yet low-shrinking and resistant to thermal shock in a red-hot mold, becoming scarce with sand mining, and the reverberant stone mandapams of Chola temples where the sharp attack of a bell-metal thalam stays clear over drums during deeparadhana and Tevaram singing?",
        "expected_slugs": ["concept-swamimalai-cauvery-fine-silt-clay-and-chola-temple-ritual-acoustics-terroir"],
    },
    {
        "id": "SMC-07",
        "title": "Swamimalai Traditional Sthapathi Bronze Casters' Guilds & Temple Mandis",
        "query": "How is the cymbal trade of Swamimalai's hereditary Vishwakarma sthapathi households organised: home pattarai workshops making cymbals as a side line beside icons, Vishwakarma sangams, craft cooperatives, Poompuhar and the bronze icons GI, temple and Adheenam orders with engraved donor pairs, Kumbakonam vessel bazaars, Mahamaham festival stalls and Mylapore music dealers, and pressures from tin prices and cheap imports?",
        "expected_slugs": ["institution-swamimalai-traditional-sthapathi-bronze-casters-guilds-and-temple-mandis"],
    },
    {
        "id": "SMC-08",
        "title": "Tevaram & Silappadikaram Arangetru Kaathai on Thalam Rhythmic Cymbals",
        "query": "What do Tamil texts say about thalam cymbals: the Tevaram hymns naming thalam among the instruments of Shiva's dance, the Periya Puranam story of Sambandar receiving golden cymbals at Thirukolakka from Thalapureeswarar with sound from Osai Kodutha Nayaki, and the rhythm terms paani, thookku and seer in the Silappadikaram Arangetru Kaathai on Madhavi's debut?",
        "expected_slugs": ["text-tevaram-and-silappadikaram-aranketru-kaathai-on-thalam-rhythmic-cymbals"],
    },
]


def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]


def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Swamimalai Bell-Metal Thalam Cymbal Lost-Wax Casting & Acoustic Tuning")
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
