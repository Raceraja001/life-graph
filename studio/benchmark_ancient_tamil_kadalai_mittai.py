#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Kovilpatti Kadalai Mittai, Groundnut Agronomy & Jaggery Crystallization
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
        "id": "KDL-01",
        "title": "Karisal Groundnut Rotary-Drum Roasting, Pellicle Dehulling & Muram Split Halves",
        "query": "How do Kovilpatti kadalai mittai makers prepare groundnut kernels: dry-roasting rainfed Karisal nilakkadalai in firewood rotary drums or heated river sand at 130-140°C without scorching, rubbing through abrasive rollers to strip the red seed coat pellicle, and winnowing on bamboo muram trays into uniform split halves (paruppu)?",
        "expected_slugs": [
            "technology-groundnut-roasting-dehulling-and-split-selection-technology"
        ]
    },
    {
        "id": "KDL-02",
        "title": "Paagu Aakkal, Okra Scum Skimming & Kallu Paagu Hard-Crack Stage",
        "query": "Which syrup-making technique dissolves sulfur-free jaggery and palmyra karupatti, skims the grey scum with okra or deola mucilage clarificants, boils the paagu in a bronze uruli to the hard-crack kallu paagu stage of 145-150°C tested by a thread snapping in cold water, then folds in sukku, cardamom and roasted groundnuts?",
        "expected_slugs": [
            "technology-jaggery-syrup-clarification-paagu-temperature-and-cooling-crystallization"
        ]
    },
    {
        "id": "KDL-03",
        "title": "Bell-Metal Uruli, Thuzhavi Paddles, Marachattam Trays & Kuzhavi Rolling Pins",
        "query": "What workshop tool-kit includes heavy thick-bottomed bell-metal vengalam and brass urulis with uniform thermal retention and no hot spots, long hardwood thuzhavi stirring paddles, oiled teakwood marachattam rolling trays and circular kuzhavi rolling pins calibrated for uniform slab thickness?",
        "expected_slugs": [
            "artifact-traditional-brass-uruli-boiling-pans-and-wooden-framing-trays"
        ]
    },
    {
        "id": "KDL-04",
        "title": "Golden-Amber Peanut Brittle Bars with Sukku & Elakkai",
        "query": "What finished sweet consists of rectangular golden-amber peanut brittle bars studded with split roasted groundnut halves in a glossy translucent jaggery matrix that snaps cleanly, spiced with dried ginger sukku to balance digestive heat and green cardamom elakkai, sold at railway stations and temple fairs?",
        "expected_slugs": [
            "artifact-kadalai-mittai-brittle-slabs-spiced-with-dried-ginger-and-cardamom"
        ]
    },
    {
        "id": "KDL-05",
        "title": "Sucrose Inversion, Glass Transition Tg & Maillard Pyrazine Aromas",
        "query": "What physical chemistry explains how partial weak-acid inversion of sucrose into glucose and fructose inhibits grainy crystallization, how the evaporated melt passes its glass transition temperature Tg to freeze into an amorphous supercooled sugar glass with brittle fracture rheology, and how caramelization and Maillard browning form furans and pyrazines?",
        "expected_slugs": [
            "concept-caramelization-sugar-inversion-and-glass-transition-rheology"
        ]
    },
    {
        "id": "KDL-06",
        "title": "Karisal Kadu Montmorillonite Vertisols & Manavari Groundnut Pod Filling",
        "query": "What agrarian terroir of the Karisal Kadu rain-shadow tract, with calcium-rich montmorillonite black vertisol soils that swell and crack, grows manavari rainfed groundnut whose gynophore pegs push pods into the clay and whose moisture stress during pod filling gives small-seeded, dense, high-oil kernels unlike irrigated wetland cultivars?",
        "expected_slugs": [
            "concept-black-soil-karisal-groundnut-terroir-and-rainfed-oil-rich-pod-agronomy"
        ]
    },
    {
        "id": "KDL-07",
        "title": "Water Activity Below 0.40, Sorption Isotherms & Sticky Deliquescence",
        "query": "Why does peanut brittle keep for months without preservatives: moisture sorption isotherms showing water activity below 0.40 that stops bacteria and moulds, hygroscopic moisture uptake that plasticizes the sugar glass and causes sticky deliquescence, groundnut polyphenol and ginger gingerol antioxidants against rancidity, and the dry low-humidity Kovilpatti climate?",
        "expected_slugs": [
            "concept-sweetmeat-preservation-shelf-life-and-hydroscopic-equilibrium-in-palai-climates"
        ]
    },
    {
        "id": "KDL-08",
        "title": "Kovilpatti Pandya-Country Market Town on Black Karisal Soils",
        "query": "Which semi-arid market town of the old Pandya country in Thoothukudi district at lat 9.1700 lng 77.8700, on mineral-rich black karisal soils and the Madurai-Tirunelveli railway line, is the home town of kadalai mittai and also a centre of match-stick making and dryland agro-processing?",
        "expected_slugs": [
            "place-kovilpatti-ancient-pandya-kadalai-mittai-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Kovilpatti Kadalai Mittai, Groundnut Agronomy & Jaggery Crystallization")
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
