#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Manamadurai Black Pottery, Vaigai Clay Terroir & Acoustic Ghatam Craft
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
        "id": "MNM-01",
        "title": "Vaigai Floodplain Clay, Settling-Pit Levigation, Dung Temper & Chakkaram",
        "query": "Which pottery technology digs sedimentary clay from ancient Vaigai river floodplain beds, levigates it through a cascade of settling pits to remove grit, tempers it with fine quartz sand, lead-free iron-rich silt and cattle dung for elasticity, and throws it on the flywheel chakkaram potter's wheel with precise wall tapering?",
        "expected_slugs": [
            "technology-vaigai-alluvial-clay-levigation-mineral-tempering-and-wheel-throwing"
        ]
    },
    {
        "id": "MNM-02",
        "title": "Chulai Clamp Kiln, Tamarind Wood Fuel & Paddy-Husk Vent Sealing",
        "query": "How do Manamadurai potters fire greenware in a semi-subterranean chulai clamp kiln insulated with broken sherds and mud daub, using tamarind wood up to 900-1000°C, then hermetically seal the vents with paddy husk and saw dust at peak heat to black-smudge the pots to a mirror-like black lustre?",
        "expected_slugs": [
            "technology-reducing-atmosphere-clamp-kiln-firing-and-carbonaceous-black-smudging"
        ]
    },
    {
        "id": "MNM-03",
        "title": "Metal-Filled Ghatam Beaten with the Thattukattai to Concert Shruti",
        "query": "What Carnatic percussion clay pot is thrown from ultra-dense Vaigai clay blended with brass and copper filings and beaten with a wooden thattukattai mallet to a uniform bell-like thickness so it rings with metallic naadam pitched to the concert shruti, alongside heavy clay mortars?",
        "expected_slugs": [
            "artifact-manamadurai-acoustic-ghatam-percussion-vessels-and-clay-mortars"
        ]
    },
    {
        "id": "MNM-04",
        "title": "Thermal-Shock Cooking Paanai, Evaporative Kooja Coolers & Pebble Burnishing",
        "query": "Which everyday earthenware set includes round-bottomed cooking paanai resisting thermal shock on a firewood hearth, porous spouted kooja water coolers chilling water by microporous evaporative cooling, fitted lids and wide basins burnished with river-stone pebbles?",
        "expected_slugs": [
            "artifact-black-and-red-ware-cooking-paanai-burnished-water-coolers-and-lids"
        ]
    },
    {
        "id": "MNM-05",
        "title": "CO Reduction of Hematite to Magnetite and Wüstite with Pyrolytic Carbon",
        "query": "What solid-state chemistry explains carbon monoxide in a sealed kiln reducing hematite Fe2O3 to magnetite Fe3O4 and wüstite FeO, while pyrolytic cracking of paddy husk hydrocarbons deposits microcrystalline carbon locked within the vitrified clay matrix?",
        "expected_slugs": [
            "concept-pyrochemical-reduction-iron-oxide-phase-changes-and-carbon-deposition"
        ]
    },
    {
        "id": "MNM-06",
        "title": "Helmholtz Cavity, Young's Modulus & Parabolic Neck Tapering",
        "query": "What physics concept explains the Helmholtz resonance of a narrow-necked spherical clay pot cavity, flexural wave propagation governed by the Young's modulus of vitrified tempered clay, a parabolic wall-thickness gradient tapering toward the neck, and frequency damping under rhythmic hand strikes?",
        "expected_slugs": [
            "concept-acoustic-tonal-resonance-wall-thickness-gradient-and-clay-elasticity"
        ]
    },
    {
        "id": "MNM-07",
        "title": "Feldspar, Mica & Hornblende Silt Fabric Linking Keezhadi to Manamadurai",
        "query": "What petrological concept traces Vaigai basin silts rich in feldspar, mica flakes and ferromagnesian minerals like hornblende in thin-section, linking Iron Age urn burials and Keezhadi Tamil-Brahmi inscribed black-and-red ware sherds to living Manamadurai potting lineages?",
        "expected_slugs": [
            "concept-vaigai-riverine-silt-petrology-and-ancient-black-and-red-ware-heritage"
        ]
    },
    {
        "id": "MNM-08",
        "title": "Manamadurai Riverside Town at lat 9.7000 lng 78.4500",
        "query": "Which Sivaganga district riverside town on the sacred Vaigai at lat 9.7000 lng 78.4500, downstream of Keezhadi, is globally renowned for lustrous black pottery, terracotta votive horses and acoustic ghatam percussion instruments?",
        "expected_slugs": [
            "place-manamadurai-ancient-vaigai-black-pottery-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Manamadurai Black Pottery, Vaigai Clay Terroir & Acoustic Ghatam Craft")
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
