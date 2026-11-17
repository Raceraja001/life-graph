#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Silk Cotton Ilavam Panju & Organic Herbal Bedding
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
        "id": "ILV-01",
        "title": "Climbing Bombax & Ceiba Trees, Unopened Pods, Rooftop Sun-Drying & Sieve Seed Removal",
        "query": "How are ilavam panju pods harvested: climbing tall spiny Bombax ceiba and Ceiba pentandra kapok trees with hooked bamboo poles to pluck mature unopened green-brown pods before dehiscence, sun-drying them on terrace rooftops until the woody exocarp cracks, and shaking and beating the floss through wire sieves to dislodge the oily black seeds without tearing the fibres?",
        "expected_slugs": [
            "technology-ilavam-panju-pod-harvesting-sun-drying-and-manual-seed-separation"
        ]
    },
    {
        "id": "ILV-02",
        "title": "Villadithal Fluffing, Vetiver & Neem Blending, Twill Casing Stuffing & Tufting",
        "query": "Which mattress-making technique fluffs seedless silk-cotton floss with a vibrating bow string (villadithal), blends it with cooling vetiver khus roots or dried neem leaf sachets against bedbugs, hand-stuffs it into heavy unbleached cotton twill casings and quilts it with long-needle tufting knots so the filling does not clump or migrate?",
        "expected_slugs": [
            "technology-cotton-casing-fluffing-and-quilted-herbal-mattress-fabrication"
        ]
    },
    {
        "id": "ILV-03",
        "title": "Metthai Mattresses, Thalaiyanai Pillows & Urulai Thalaiyanai Bolsters",
        "query": "What heirloom Tamil bedding includes heavy hand-beaten kapok metthai mattresses, neck-supporting thalaiyanai head pillows and firm cylindrical urulai thalaiyanai side bolsters, prized for non-sagging elasticity restored by sun-airing, zero heat retention and orthopaedic spinal alignment?",
        "expected_slugs": [
            "artifact-hand-beaten-ilavam-panju-mattresses-and-cylindrical-bolsters"
        ]
    },
    {
        "id": "ILV-04",
        "title": "Salladai Wire-Mesh Sieves, Gut-Stringed Panju Vil, Kottai Mallet & Koni Oosi Bodkins",
        "query": "What artisan toolkit consists of round wooden-rimmed wire-mesh salladai sieves for dropping kapok seeds, a two-metre flexible bamboo panju vil bow with a gut string struck by a dumbbell-shaped wooden kottai mallet, and long curved steel koni oosi needle bodkins for deep mattress tufting?",
        "expected_slugs": [
            "artifact-perforated-seed-separation-sieves-and-bamboo-fluffing-bows"
        ]
    },
    {
        "id": "ILV-05",
        "title": "Single-Cell Hollow Lumen, 80-90% Air, Waxy Cutin & Buoyancy Exceeding Cork",
        "query": "What fibre microstructure explains kapok's lightness: a single-celled hollow tube with a thin cellulose-lignin wall and a lumen of 80-90 percent air by volume, a waxy cutin coating that makes it hydrophobic yet oleophilic, ultra-low bulk density, and floatation buoyancy exceeding cork used in life jackets?",
        "expected_slugs": [
            "concept-hollow-lumen-cellulose-microstructure-and-hydrophobic-buoyancy"
        ]
    },
    {
        "id": "ILV-06",
        "title": "Urakkam Physiology, Heat-Shedding Bedding, Pitta Cooling & Insomnia Relief",
        "query": "According to Siddha sleep medicine, why does a silk-cotton bed, unlike synthetic polyurethane foam or wool, avoid trapping metabolic body heat, passively dissipate heat and sweat, cool aggravated pitta (azhal), prevent prickly heat rashes and night sweats, and relieve insomnia for restorative sleep?",
        "expected_slugs": [
            "concept-siddha-somnology-thermal-dissipation-and-pitta-cooling-sleep-therapeutics"
        ]
    },
    {
        "id": "ILV-07",
        "title": "Eastern Ghats-Slope Rain Shadow, Red Loams, Crimson Bombax Blooms & Pollinator Birds",
        "query": "What dryland ecology on the eastern rain-shadow slopes of the Western Ghats lets deciduous red-flowering Bombax ceiba and bund-planted Ceiba pentandra thrive in semi-arid red loam soils with drought tolerance and carbon sequestration, their crimson nectar blooms feeding flocks of mynas, sunbirds and migratory rosy starlings?",
        "expected_slugs": [
            "concept-western-ghats-rainshadow-agroforestry-and-bombax-ceiba-ecology"
        ]
    },
    {
        "id": "ILV-08",
        "title": "Rajapalayam Foothill Town in Virudhunagar District",
        "query": "Which historic textile and agrarian town at the foothills of the Western Ghats in Virudhunagar district at lat 9.4500 lng 77.5500, with fertile red soils, mango orchards, cotton ginning mills and its own hound breed, is famed for artisanal ilavam panju natural mattress craft?",
        "expected_slugs": [
            "place-rajapalayam-ancient-western-ghats-ilavam-panju-haven"
        ]
    }
]
def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Silk Cotton Ilavam Panju & Organic Herbal Bedding")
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
