#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Palmyra Karuppatti & Panang-Kalkandu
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
        "id": "KRP-01",
        "title": "Seashell-Lime Padaneer Inhibition, Iron Koparai Boiling & Scum Skimming",
        "query": "Which palmyra technology coated earthen tapping pots with slaked seashell lime to hold padaneer at pH 7.5-8.2, filtered sap through palm-fibre sieves, and boiled it in shallow iron koparai over palm-frond fire while skimming scum with perforated wooden ladles?",
        "expected_slugs": [
            "technology-padaneer-seashell-lime-inhibition-open-iron-pan-boiling-and-scum-skimming"
        ]
    },
    {
        "id": "KRP-02",
        "title": "Chirattai Shell Molding & Buried Clay-Pot Kalkandu Crystallization",
        "query": "How was soft-ball stage palm syrup poured into halved polished coconut shell chirattai molds to set karuppatti, while clarified syrup was sealed in unglazed earthen pots buried underground for 90 days to grow panang-kalkandu?",
        "expected_slugs": [
            "technology-karuppatti-chirattai-molding-and-clay-pot-panang-kalkandu-slow-crystallization"
        ]
    },
    {
        "id": "KRP-03",
        "title": "Hemispherical Udangudi Karuppatti Blocks & Amber Kalkandu Crystals",
        "query": "What finished sweeteners were hemispherical dark-amber karuppatti domes bearing circular coconut-shell impressions and sparkling amber rhomboid panang-kalkandu crystal druses harvested from terracotta ripening pots?",
        "expected_slugs": [
            "artifact-udangudi-karuppatti-coconut-shell-blocks-and-crystalline-panang-kalkandu-clusters"
        ]
    },
    {
        "id": "KRP-04",
        "title": "200-Litre Koparai, Teak Thuduppu Oars & Kotti Export Baskets",
        "query": "What boiling-yard equipment comprised massive 200-litre cast-iron koparai pans over long flue hearths, broad teak thuduppu stirring oars preventing scorching, and woven palm-frond kotti kudai baskets packing jaggery for maritime export?",
        "expected_slugs": [
            "artifact-heavy-cast-iron-boiling-koparai-wooden-stirring-oars-and-palm-leaf-kudai-baskets"
        ]
    },
    {
        "id": "KRP-05",
        "title": "Calcium Hydroxide Inversion Prevention & Maillard Caramel Kinetics",
        "query": "What chemistry concept explains calcium hydroxide protecting the alpha-1,2-glycosidic bond of sucrose from invertase and acid hydrolysis into glucose and fructose, and Maillard reactions at 115-120 degrees forming maltol and furanone flavours?",
        "expected_slugs": [
            "concept-sucrose-inversion-prevention-by-calcium-hydroxide-and-caramelization-kinetics"
        ]
    },
    {
        "id": "KRP-06",
        "title": "Iron-Potassium Polyphenol Matrix & GI 35-42 Palm Jaggery",
        "query": "What nutritional concept describes unrefined palm jaggery retaining 5-11 mg iron and 1000 mg potassium per 100 g with polyphenols that slow glucose absorption, giving glycemic index 35-42 versus refined sugar 68 and supporting postpartum hemoglobin?",
        "expected_slugs": [
            "concept-polyphenolic-antioxidant-dense-mineral-matrix-and-low-glycemic-nutritional-biochemistry"
        ]
    },
    {
        "id": "KRP-07",
        "title": "Metastable Supersaturation & Capillary Terracotta Crystal Growth",
        "query": "What crystallization concept explains capillary evaporation through micro-porous terracotta walls maintaining metastable supersaturation so monoclinic sucrose crystals grow on palm-leaf rib seeds over three months without secondary nucleation?",
        "expected_slugs": [
            "concept-supersaturated-pan-cooling-nucleation-and-crystal-lattice-growth-in-porous-earthenware"
        ]
    },
    {
        "id": "KRP-08",
        "title": "Udangudi Teri Red Dunes & GI-Tagged Karuppatti",
        "query": "What place in Thoothukudi district on red Teri sand dunes, with mineral-dense groundwater feeding millions of palmyra palms, is famous for GI-tagged karuppatti and buried clay-pot rock candy yards?",
        "expected_slugs": [
            "place-udangudi-ancient-teri-panai-karuppatti-and-panang-kalkandu-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Palmyra Karuppatti & Panang-Kalkandu")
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
