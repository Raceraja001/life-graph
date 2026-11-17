#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Elakkai Cardamom Spicery & Montane Agroforestry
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
        "id": "ELA-01",
        "title": "Pedicel-Intact Picking, Washing-Soda Chlorophyll Wash & 45-50 C Flue Curing",
        "query": "Which Elettaria cardamomum technology picks capsules every 15 to 25 days with the pedicel left intact, washes them in a 2 percent washing-soda sodium carbonate bath that retains vivid green chlorophyll, and cures them in wood-fired flue pipes at 45 to 50 degrees C for 24 to 30 hours until moisture falls from 80 percent to 10 to 12 percent?",
        "expected_slugs": [
            "technology-elettaria-cardamomum-shade-agroforestry-capsule-picking-and-flue-curing"
        ]
    },
    {
        "id": "ELA-02",
        "title": "Copper-Still Cardamom Oil & Thamboolam Betel Quid",
        "query": "How was cardamom oil distilled in tinned copper stills with a vapour pipe and water-cooled condenser pot, and how were crushed cardamom seeds folded with areca nut slivers and edible seashell kilinjal lime into Piper betle vetrilai leaves as a royal Thamboolam digestif?",
        "expected_slugs": [
            "technology-cardamom-seed-hydrodistillation-and-pan-supari-thamboolam-infusion"
        ]
    },
    {
        "id": "ELA-03",
        "title": "Double-Lined Gunny Sacks & Mud-Brick Terracotta Kilns",
        "query": "What artifacts include green cardamom capsules packed in airtight moisture-proof double-lined woven jute gunny sacks, and mud-brick curing houses whose fireboxes burn jungle hardwood billets feeding terracotta fired-clay flue ducts?",
        "expected_slugs": [
            "artifact-sun-dried-and-flue-cured-green-cardamom-capsules-and-terracotta-curing-kilns"
        ]
    },
    {
        "id": "ELA-04",
        "title": "Elakkai-Ural, Gold-Leaf Chellam & Rosewood Caskets",
        "query": "What objects include yali-carved cast-brass elakkai-ural cardamom mortars, hinged gold and silver gold-leaf chellam betel boxes carried by Sangam nobility, and compartmentalized rosewood caskets with attar phials used by spice merchants?",
        "expected_slugs": [
            "artifact-carved-brass-cardamom-crushers-gold-leaf-elakkai-boxes-and-perfume-caskets"
        ]
    },
    {
        "id": "ELA-05",
        "title": "Ester-to-Ether Ratio, TRPM8 Cooling & Pepsinogen Release",
        "query": "What aroma chemistry concept explains cardamom oil's 35 to 45 percent alpha-terpinyl acetate ester giving sweet floral balsamic notes and 30 to 40 percent 1,8-cineole eucalyptol ether giving camphoraceous TRPM8 cooling, with the volatiles acting as sialagogues that trigger salivary secretion and gastric pepsinogen release?",
        "expected_slugs": [
            "concept-1-8-cineole-and-alpha-terpinyl-acetate-volatile-ester-aroma-chemistry"
        ]
    },
    {
        "id": "ELA-06",
        "title": "Cullenia exarillata & Mesua ferrea Canopy, Mycorrhizal Rhizome Exchange",
        "query": "What ecological concept describes cardamom as an obligate shade-dwelling rhizomatous herb beneath Cullenia exarillata and Mesua ferrea ironwood canopies, needing relative humidity above 80 percent and friable humus loam where arbuscular mycorrhizal fungi trade phosphorus with its shallow rhizome?",
        "expected_slugs": [
            "concept-elettaria-rhizomatous-understory-canopy-symbiosis-and-montane-microclimate"
        ]
    },
    {
        "id": "ELA-07",
        "title": "Tridosha-Harmonizing Pitta-Cooling Elam, Anti-Emetic & Breath-Sweetening",
        "query": "Which Siddha concept treats Elam as a Tridosha-harmonizing spice that, unlike other pungents, cools excess Pitta, stops nausea, vomiting and morning sickness, relieves dyspepsia and burning acidity, and sweetens foul oral breath?",
        "expected_slugs": [
            "concept-siddha-cardamom-pitta-cooling-carminative-gastronomy-and-anti-emetic-therapeutics"
        ]
    },
    {
        "id": "ELA-08",
        "title": "Bodi Mettu Pass, High Ranges & Madurai-Coromandel Route",
        "query": "Which Theni district town at lat 10.0104 lng 77.3486, beneath the High Ranges and the Bodi Mettu hairpin ghat road, funnels green cardamom from the Anaimalai-Periyar rainforest estates to Madurai and the Coromandel ports of Thoothukudi and Nagapattinam?",
        "expected_slugs": [
            "place-bodinayakkanur-ancient-western-ghats-elakkai-cardamom-spicery-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Elakkai Cardamom Spicery & Montane Agroforestry")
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
