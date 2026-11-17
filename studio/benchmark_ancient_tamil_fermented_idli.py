#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Black Gram & Fermented Rice Batter Thermodynamics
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
        "id": "IDL-01",
        "title": "Soaked Dehulled Ulundu, Kulavi Pestle, Chilled-Water Sprinkling & Floating Mucilage Foam",
        "query": "How is soaked dehulled ulundu black gram (Vigna mungo) hand-ground in a granite aattukal by turning the kulavi pestle while sprinkling small increments of chilled water and swirling the slurry until the arabinogalactan mucilage whips into a fluffy glossy white foam that floats in water, before folding it with coarse rava-like parboiled idli rice?",
        "expected_slugs": [
            "technology-wet-stone-mortar-grinding-and-ulundu-mucilage-emulsification"
        ]
    },
    {
        "id": "IDL-02",
        "title": "Overnight 28-32°C Rise, pH 4.5, Muslin-Lined Tiered Plates & Idli Paanai Steaming",
        "query": "What process leaves rice and black gram idli batter overnight at 28-32°C so it doubles in volume as CO2 and lactic acid lower the pH to about 4.5, then ladles it onto wet unbleached muslin cloth over multi-tiered perforated plates and steams it ten to twelve minutes in a closed idli paanai until starch gelatinizes into soft spongy cakes?",
        "expected_slugs": [
            "technology-lactic-heterofermentative-batter-leavening-and-cloth-steam-vaporization"
        ]
    },
    {
        "id": "IDL-03",
        "title": "Monolithic Black Granite Basin, Egg-Shaped Kulavi & Porous Clay Kudam With Perforated Plates",
        "query": "Which traditional idli kitchen equipment consists of a heavy monolithic black granite aattukal basin with a deep central cavity and a spherical egg-shaped kulavi pestle calibrated by kal thachar stone-cutters to shear dal without scorching, and a porous earthenware steaming kudam with a water reservoir, stacked perforated clay or bronze plates and a tight clay lid?",
        "expected_slugs": [
            "artifact-monolithic-granite-aattukal-wet-grinders-and-earthen-steaming-kudams"
        ]
    },
    {
        "id": "IDL-04",
        "title": "Handloom Idli Thuni, Condensation Drain, Brass Tumbler Moulds & Mandharai Leaf-Lined Baskets",
        "query": "What are the reusable loosely woven handloom unbleached cotton idli thuni cloths that let steam permeate and condensation drain for non-stick release, and the tall cylindrical brass tumbler moulds and palmyra or mandharai Bauhinia leaf-lined bamboo baskets used to steam the log-shaped Kanchipuram kovil idli that is sliced for devotees?",
        "expected_slugs": [
            "artifact-woven-unbleached-cotton-idli-cloths-and-spiced-kovil-idli-steamer-moulds"
        ]
    },
    {
        "id": "IDL-05",
        "title": "Arabinogalactan-Globulin Viscoelastic Interfacial Films Preventing Bubble Coalescence",
        "query": "How do high molecular weight arabinogalactan polysaccharides of black gram mucilage complex with globulin proteins to form viscoelastic air-water interfacial films around bubbles, slowing drainage, Ostwald ripening and coalescence so the batter retains CO2 and its low density as gas expands under boiling steam, explaining why other pulses cannot replace ulundu?",
        "expected_slugs": [
            "concept-arabinogalactan-protein-foam-stabilization-and-gas-retention-rheology"
        ]
    },
    {
        "id": "IDL-06",
        "title": "Leuconostoc to Lactobacillus fermentum and Candida Succession, B-Vitamins & Phytic Acid Breakdown",
        "query": "What microbial succession in spontaneous idli batter begins with heterofermentative Leuconostoc mesenteroides producing CO2, gives way as pH falls to Lactobacillus fermentum, Enterococcus and Candida and Saccharomyces yeasts, runs faster in hot summers and slower on cool monsoon nights, and raises thiamine and riboflavin while degrading phytic acid to free iron and zinc?",
        "expected_slugs": [
            "concept-leuconostoc-mesenteroides-symbiosis-and-ambient-temperature-kinetics"
        ]
    },
    {
        "id": "IDL-07",
        "title": "Varadaraja Perumal Naivedyam: Milagu, Jeera, Sukku, Hing & Ghee Under Vaikhanasa Agama",
        "query": "What temple culinary canon at Sri Varadaraja Perumal in Kanchipuram slow-steams giant cylindrical idlis for hours seasoned with stone-crushed milagu black pepper, jeera, sukku dried ginger, curry leaves, hing and pure cow ghee, cooked without onion or garlic and offered as naivedyam under Vaikhanasa Agama rules before distribution as prasadam?",
        "expected_slugs": [
            "concept-kanchipuram-temple-prasadam-culinary-canons-and-spiced-steamed-idli"
        ]
    },
    {
        "id": "IDL-08",
        "title": "Tondai-Nadu City of a Thousand Temples on the Vegavathi Famed for Spiced Temple Idli",
        "query": "Which city of a thousand temples in Tondai-Nadu on the Vegavathi and Palar rivers at lat 12.8342 lng 79.7036 in northern Tamil Nadu, home to the Varadaraja Perumal madapalli, has given its name to a pepper-cumin-ghee spiced steamed temple idli served across South India?",
        "expected_slugs": [
            "place-kanchipuram-ancient-tondainadu-idli-steaming-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Black Gram & Fermented Rice Batter Thermodynamics")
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
