#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Kollimalai Black Pepper & Wild Malabar Spicery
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
        "id": "MLG-01",
        "title": "Runner Cuttings on Silver Oak, Jackfruit & Murungai Standards with Pre-Monsoon Canopy Lopping",
        "query": "How do Kollimalai hill growers propagate black pepper by rooting runner cuttings in shaded nursery beds, planting them at the base of living Silver Oak (Grevillea robusta), jackfruit and murungai shade-tree standards, climbing bamboo ladders to tie and train the trailing vines up the trunks, and lopping and pollarding the shade canopy before the monsoon to admit sunlight for spike flowering?",
        "expected_slugs": [
            "technology-montane-black-pepper-vine-propagation-and-shade-tree-lopping"
        ]
    },
    {
        "id": "MLG-02",
        "title": "Hot-Water Blanching, Polyphenol Oxidase Heap Sweating & Sun-Curing to 10-12% Moisture",
        "query": "Which pepper curing process picks berry spikes when the first drupes turn red, blanches them in hot water for about a minute to activate polyphenol oxidase, heap-sweats them under jute sacks for 24-48 hours to accelerate enzymatic blackening, and sun-dries them on woven bamboo mats to 10-12% moisture as corrugated wrinkled black peppercorns?",
        "expected_slugs": [
            "technology-pepper-drupe-fermentation-sun-curing-and-black-wrinkle-desiccation"
        ]
    },
    {
        "id": "MLG-03",
        "title": "Kothu Eni Single-Pole Bamboo Ladders, Coir-Woven Drying Mats & Ammi-Ural Granite Mortars",
        "query": "What pepper hill-gear includes the kothu eni, a lightweight single-pole bamboo ladder with alternating side pegs reaching canopy vines up to 10 metres, porous coir-woven and split-bamboo drying mats, and heavy granite ammi grinding slabs and ural mortars with wooden ulakkai pestles for cracking peppercorns into milagu podi?",
        "expected_slugs": [
            "artifact-coir-woven-pepper-drying-mats-bamboo-climbing-ladders-and-granite-mortars"
        ]
    },
    {
        "id": "MLG-04",
        "title": "TGSEB Bold Black Peppercorns Above 550 g/L & Stream-Retted Vellai Milagu White Pepper",
        "query": "What finished pepper products include Tellicherry Garbled Special Extra Bold black peppercorns above 4.25 mm with bulk density over 550 g per litre and beta-caryophyllene and limonene terpene aroma, and white pepper (vellai milagu) made by retting ripe red berries in sacks in running mountain streams until the outer pericarp pulp rubs off?",
        "expected_slugs": [
            "artifact-cured-tellicherry-black-peppercorns-and-white-macerated-pepper"
        ]
    },
    {
        "id": "MLG-05",
        "title": "1-Piperoylpiperidine Glucuronidation Inhibition, CYP3A4 & Curcumin Bioavailability",
        "query": "How does piperine (1-piperoylpiperidine) act as a bioenhancer: stimulating intestinal brush-border enzymes, inhibiting hepatic UDP-glucuronyltransferase glucuronidation, CYP3A4 and P-glycoprotein efflux so curcumin blood levels rise about 2,000%, explaining the Trikatu formula, with TRPV1 thermogenic and anti-inflammatory effects?",
        "expected_slugs": [
            "concept-piperine-alkaloid-pharmacokinetics-and-thermogenic-bioavailability"
        ]
    },
    {
        "id": "MLG-06",
        "title": "Charnockite Plateau at 1,000-1,300 m, Mist Cover & UV-Driven 5.5-7.5% Piperine",
        "query": "What terroir of an isolated Eastern Ghats charnockite plateau at 1,000-1,300 m, with continuous winter mist, two monsoons, humic red-loam shola forest soils and intense high-altitude ultraviolet radiation, stresses pepper vines into 5.5-7.5% defensive piperine compared with 3-4% in low-elevation plains cultivars?",
        "expected_slugs": [
            "concept-kolli-hills-montane-evergreen-microclimate-and-high-piperine-terroir"
        ]
    },
    {
        "id": "MLG-07",
        "title": "Alexandria-Berenike Monsoon Fleets, Gold Aurei & Pliny's 100 Million Sesterces Lament",
        "query": "How did Roman merchant fleets from Alexandria sail via the Red Sea ports of Berenike and Myos Hormos on the southwest Hippalus monsoon wind to Muziris and Tamil ports, exchanging gold aurei and silver denarii for black pepper, so that Pliny the Elder lamented a drain of 100 million sesterces a year from the Roman Empire?",
        "expected_slugs": [
            "concept-yavana-maritime-spice-trade-and-roman-denarii-drain-in-sangam-era"
        ]
    },
    {
        "id": "MLG-08",
        "title": "Valvil Ori's Namakkal Hill: Arapaleeswarar, Agaya Gangai & Wild Pepper Vines",
        "query": "Which mist-clad mountain range in Namakkal district at lat 11.2500 lng 78.3500, ruled by the Sangam archer chieftain Valvil Ori of the seven great patrons, is known for the Arapaleeswarar temple, the Agaya Gangai waterfall, Siddha medicinal herbs and wild black pepper vines?",
        "expected_slugs": [
            "place-kollimalai-ancient-malai-nadu-black-pepper-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Kollimalai Black Pepper & Wild Malabar Spicery")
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
