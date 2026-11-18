#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Tirunelveli Fermented Wheat Milk (Gothumai Paal) Halwa,
Copper Cauldron (Uruli) Simmering & Pure Cow Ghee Reduction.

8 retrieval probes (TNH-01 .. TNH-08) against rag_chunks; requires 8/8 Top-1.
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "TNH-01",
        "title": "Technology: Whole Wheat Steeping, Souring & Muslin Milk Extraction",
        "query": "How do Tirunelveli halwa makers steep whole samba wheat kernels for a day, grind them on a stone aattukkal, squeeze the slurry through muslin cloth to extract white gothumai paal starch milk, and let it ferment and settle overnight before decanting the sour top water?",
        "expected_slugs": ["technology-whole-wheat-steeping-lactic-fermentation-and-milk-extraction"],
    },
    {
        "id": "TNH-02",
        "title": "Technology: Copper Uruli Woodfire Stirring & Cow Ghee Caramelization",
        "query": "What are the stages of alva kindudhal in Tirunelveli: cooking wheat milk with cane sugar and dark burnt-sugar caramel water in a copper uruli over wood embers, beating in pure cow ghee ladle by ladle for hours, until the mass leaves the pan and ghee oozes out at the end point?",
        "expected_slugs": ["technology-thick-copper-uruli-woodfire-stirring-and-pure-ghee-caramelization"],
    },
    {
        "id": "TNH-03",
        "title": "Artifact: Translucent Amber Tirunelveli Halwa Served Hot on Leaf",
        "query": "What does authentic Tirunelveli halwa look and feel like as a finished sweet: glassy translucent deep amber, elastic jelly-like chew, wet ghee gloss, served hot by weight on banana leaf or palm leaf, and how does it differ from Karachi cornflour halwa and Kozhikode halwa?",
        "expected_slugs": ["artifact-translucent-amber-ghee-glossed-tirunelveli-halwa-and-leaf-wraps"],
    },
    {
        "id": "TNH-04",
        "title": "Artifact: Heavy Copper Urulis & Wooden Thuzhavi Paddles",
        "query": "Describe the heavy wide copper uruli cauldrons with ring handles used for halwa, why copper's thermal conductivity matters, how kalaiyar tinsmiths tin them inside with navacharam flux, and why long wooden thuzhavi paddles are used instead of iron spatulas.",
        "expected_slugs": ["artifact-heavy-copper-uruli-cauldrons-and-long-wooden-stirring-thuzhavis"],
    },
    {
        "id": "TNH-05",
        "title": "Concept: Starch Gelatinization, Retrogradation & Ghee Emulsification",
        "query": "What starch science explains wheat halwa: gelatinization temperature raised by high sucrose and low water activity, translucency from refractive-index matching, amylose-lipid V-type complexes with ghee, and amylose and amylopectin retrogradation causing setting and staling?",
        "expected_slugs": ["concept-amylose-retrogradation-gelatinization-kinetics-and-lipid-sugar-emulsification"],
    },
    {
        "id": "TNH-06",
        "title": "Concept: Tamirabarani Soft Water & Halwa Fermentation Terroir",
        "query": "Why do Tirunelveli shopkeepers insist that only Tamirabarani river water makes true halwa: the low dissolved solids and hardness of water flowing from Pothigai over granite, and its effect on starch swelling and lactic fermentation?",
        "expected_slugs": ["concept-tirunelveli-tamirabarani-water-mineral-composition-and-fermentation-terroir"],
    },
    {
        "id": "TNH-07",
        "title": "Concept: Rajput Migration & Iruttukadai Dark Shop Lore",
        "query": "What is the story of Iruttukadai, the dark shop opposite the Nellaiappar temple that opens only in the evening under a dim bulb until sold out, and how did Rajput Singh cooks brought by a Chokkampatti zamindar from Kasi bring halwa to Tirunelveli?",
        "expected_slugs": ["concept-maratha-rajput-culinary-migration-and-iruttukadai-evening-bazaar-lore"],
    },
    {
        "id": "TNH-08",
        "title": "Institution: Halwa Family Shops, Ingredient Mandis & Trade",
        "query": "How is the Tirunelveli halwa trade organized: hereditary family shops with masters and shift stirrers on the car streets and at Tirunelveli Junction, wholesale wheat, sugar, Aavin cow ghee and firewood markets, traders' associations, adulteration checks and GI efforts?",
        "expected_slugs": ["institution-tirunelveli-traditional-halwa-bakers-guilds-and-porunai-sweetmeat-mandis"],
    },
]

# Supplementary probes for the place and text nodes (reported, not counted in the 8/8 gate).
SUPPLEMENTARY_QUERIES = [
    {
        "id": "TNH-S1",
        "title": "Place: Tirunelveli",
        "query": "Which city on the west bank of the Tamirabarani facing Palayamkottai is named for the sacred paddy hedge of the Vedasarma legend and centred on the Nellaiappar-Kanthimathi temple sung by Sambandar?",
        "expected_slugs": ["place-tirunelveli-ancient-porunai-halwa-haven"],
    },
    {
        "id": "TNH-S2",
        "title": "Text: Ballads & Chronicles of Porunai Halwa",
        "query": "What literary record exists around Tirunelveli halwa, from Tan Porunai river praise, Mukkoodal Pallu and Kuravanji to Caldwell's history, Achaya's food histories, vendor cries, proverbs and Tamil cinema?",
        "expected_slugs": ["text-regional-ballads-and-culinary-chronicles-on-porunai-wheat-milk-confections"],
    },
]


def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text}, timeout=120)
    resp.raise_for_status()
    return resp.json()["embedding"]


def run_probe(cur, item) -> bool:
    q_emb = get_embedding(item["query"])
    cur.execute("""
        SELECT node_slug, 1 - (embedding <=> %s::vector) AS sim
        FROM rag_chunks
        ORDER BY embedding <=> %s::vector
        LIMIT 5;
    """, (q_emb, q_emb))
    rows = cur.fetchall()
    top_slug, top_sim = rows[0] if rows else ("NONE", 0.0)
    expected = item["expected_slugs"]
    rank = next((i for i, (s, _) in enumerate(rows) if s in expected), None)
    status = "PASS" if rank == 0 else (f"RANK-{rank + 1}" if rank is not None else "FAIL")
    print(f"[{item['id']}] {status} | {item['title']}")
    print(f"          Top: {top_slug} ({top_sim:.4f})")
    if rank != 0:
        print(f"          Expected: {expected}")
    return rank == 0


def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Tirunelveli Wheat Milk Halwa, Copper Uruli Simmering & Cow Ghee Reduction")
    print(f"Model: {MODEL_NAME} | Dimension: 1024 | Total Queries: {len(BENCHMARK_QUERIES)}")
    print("=" * 80)

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    passed = sum(run_probe(cur, item) for item in BENCHMARK_QUERIES)
    total = len(BENCHMARK_QUERIES)

    print("-" * 80)
    print("Supplementary (place / text) probes:")
    supp = sum(run_probe(cur, item) for item in SUPPLEMENTARY_QUERIES)

    cur.close()
    conn.close()

    acc = passed / total * 100
    print("=" * 80)
    print(f"Results: {passed}/{total} passed Top-1 ({acc:.1f}%)")
    print(f"Supplementary: {supp}/{len(SUPPLEMENTARY_QUERIES)} passed Top-1")
    print("=" * 80)
    if acc < 100.0:
        sys.exit(1)


if __name__ == "__main__":
    main()
