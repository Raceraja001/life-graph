#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Kattumaram Wave-Piercing Catamarans & Surf Navigation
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
        "id": "KTM-01",
        "title": "Perumaram, Vagai & Malai-Vembu Logs, Kol-Maram Keel-Log & Oiled Coir Lashing",
        "query": "Which boat-building technology selects light buoyant Ailanthus excelsa Perumaram, Albizia procera Vagai and Melia dubia Malai-Vembu timbers, adzes them into asymmetrical hydrofoil logs with a centre Kol-Maram keel-log and flanking Pakka-Maram logs, and lashes them with high-twist fish-oil-soaked coconut coir ropes without any iron nails or metal fasteners?",
        "expected_slugs": [
            "technology-lashed-log-kattumaram-fabrication-adzing-and-coir-binding"
        ]
    },
    {
        "id": "KTM-02",
        "title": "Surf-Breaking Launch, Paai-Maram Spritsail & Thuzhai Steer Oar",
        "query": "How did kattumaram crews count wave sets to launch through high-energy surf breakers, rig a triangular cotton Paai-Maram spritsail held out by a diagonal bamboo sprit spar, and use a heavy Thuzhai or Katterumbu steer oar as rudder and leeboard to tack and keep directional stability in deep swell?",
        "expected_slugs": [
            "technology-kattumaram-surf-breaking-navigation-spritsail-rigging-and-steering"
        ]
    },
    {
        "id": "KTM-03",
        "title": "Four-Log Craft, Aniyath-Thundu Prow & Irattai-Kombu Crossbeams",
        "query": "What watercraft artifact consists of four adzed timber logs 6 to 8 m long, pegged Aniyath-Thundu prow pieces at the bow, paired Irattai-Kombu crossbeams carrying the mast-step socket, a stepped bamboo mast and a triangular woven cotton sail?",
        "expected_slugs": [
            "artifact-traditional-four-log-kattumaram-watercraft-and-bamboo-spritsail-rigs"
        ]
    },
    {
        "id": "KTM-04",
        "title": "Heart-Shaped Thuzhai Blades, Kal-Nanguram Granite Anchors & Meen-Koodu Keeps",
        "query": "What fishing gear includes long hardwood Thuzhai paddles with heart-shaped or two-bladed blades, perforated granite sinker stones on coir hawsers used as Kal-Nanguram sea-anchors to hold drift lines in currents, and porous palmyra and coir Meen-Koodu fish keeps?",
        "expected_slugs": [
            "artifact-two-bladed-paddling-thuzhai-oars-drift-anchors-and-coir-fish-baskets"
        ]
    },
    {
        "id": "KTM-05",
        "title": "Compliant Hull, Coir Hysteresis Damping & Slam Impulse Spreading",
        "query": "What naval-architecture concept explains how a non-rigid compliant hull of independently flexing and twisting logs spreads the slamming impulse of a breaking wave over time and dissipates kinetic shock by friction and hysteresis in elastic coir lashings, where a rigid monolithic hull would shatter or capsize?",
        "expected_slugs": [
            "concept-hydrodynamic-log-flexure-and-wave-energy-absorption-mechanics"
        ]
    },
    {
        "id": "KTM-06",
        "title": "Vada-Meen, Kachaan-Vaadai-Kondal Winds, Kadal-Thee & Swell Resonance",
        "query": "Which Parathavar sensory navigation lore finds direction without a magnetic compass using the Vada-Meen Pole Star, the named seasonal winds Kachaan, Vaadai and Kondal, sea-water temperature felt by hand, kadal-thee phosphorescence over fish shoals, and ocean swell resonance felt through the logs?",
        "expected_slugs": [
            "concept-neithal-stellar-swell-navigation-and-parathavar-oceanic-sensory-lore"
        ]
    },
    {
        "id": "KTM-07",
        "title": "Perum-Kadal Vettai, Erithoodu Barbed Harpoons & Sailfish and Ray Hunts",
        "query": "What concept describes Perum-Kadal Vettai deep-sea expeditions in which Parathavar crews struck pelagic sharks, sailfish and rays with barbed iron Erithoodu harpoons on coir lines, letting the fish tow the craft until exhausted, celebrated as heroic courage in Sangam verse?",
        "expected_slugs": [
            "concept-sangam-maritime-perum-kadal-voyaging-and-parathavar-harpoon-fishing"
        ]
    },
    {
        "id": "KTM-08",
        "title": "Manapad Sandstone Promontory South of Tiruchendur",
        "query": "Which Thoothukudi district fishing village at lat 8.3800 lng 78.0560, on a natural sandstone promontory south of Tiruchendur jutting into the Gulf of Mannar, is famed for treacherous offshore reefs, monstrous surf swells and intrepid kattumaram catamaran navigation lineages?",
        "expected_slugs": [
            "place-manapad-ancient-neithal-kattumaram-and-surf-navigation-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Kattumaram Wave-Piercing Catamarans & Surf Navigation")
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
