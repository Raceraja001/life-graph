#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Avinashi / Tiruppur Rainfed Cotton (Paruthi) Ginning,
Roller Churka Seed Separation & Spindle Sliver Drafting.

8 retrieval probes (AVN-01 .. AVN-08) against rag_chunks; requires 8/8 Top-1.
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "AVN-01",
        "title": "Technology: Rainfed Karisal Cotton Picking & Two-Roller Churka Ginning",
        "query": "How did Avinashi farmers grow rainfed naattu paruthi tree cotton on karisal black soil, hand-pick the open bolls in several rounds after the dew dried, and gin the seed-cotton on a hand-cranked two-roller wooden churka that pinches the lint and leaves the seed behind?",
        "expected_slugs": ["technology-rainfed-karisal-cotton-boll-harvesting-and-roller-churka-ginning"],
    },
    {
        "id": "AVN-02",
        "title": "Technology: Bow Carding & Palm-Leaf Punji Sliver Rolling",
        "query": "How did Avinashi carders open churka lint by striking the gut string of a hanging carding bow with a mallet, and how was the carded cotton then rolled around a palmyra-leaf midrib into hollow punji slivers for women to draft on the raattinam?",
        "expected_slugs": ["technology-bow-string-lint-carding-and-palm-leaf-sliver-drafting"],
    },
    {
        "id": "AVN-03",
        "title": "Artifact: Hand-Ginned Lint, Punji Slivers & Cotton Seed By-Products",
        "query": "What are the qualities of hand-ginned country cotton lint and compact punji slivers from Avinashi: staple length, strong coarse fibre, sliver size and weight, and by-products like paruthi kottai cattle feed and paruthi paal?",
        "expected_slugs": ["artifact-hand-ginned-fluffy-paruthi-cotton-lint-and-compact-punji-slivers"],
    },
    {
        "id": "AVN-04",
        "title": "Artifact: Churka Rollers, Worm Gearing & Gut-String Carding Bow Construction",
        "query": "Describe how a wooden churka gin is built, with hardwood rollers geared by carved worm threads, crank and tension wedges, and how the gut-string carding bow with its staff, bridge head and dumbbell kottan mallet is made by village carpenters.",
        "expected_slugs": ["artifact-two-roller-wooden-ginning-churkas-and-gut-string-carding-bows"],
    },
    {
        "id": "AVN-05",
        "title": "Concept: Fibre Science of Ginning, Carding & Drafting",
        "query": "What fibre physics explains roller ginning and spinning: cellulose fibre convolutions, lint detaching from the seed at the nip below its breaking strength unlike the saw gin, vibrating string frequency in carding, and inter-fibre friction and twist cohesion in drafting a sliver?",
        "expected_slugs": ["concept-cellulose-staple-length-lint-seed-shearing-friction-and-fiber-cohesion"],
    },
    {
        "id": "AVN-06",
        "title": "Concept: Noyyal Karisal Soil & Palghat Gap Wind Terroir",
        "query": "Why is the Avinashi-Noyyal plateau suited to rainfed cotton: karisal vertisol that stores monsoon water, a rain-shadow climate, and the dry Palghat Gap westerly wind that lowers humidity at boll opening and dries seed-cotton?",
        "expected_slugs": ["concept-avinashi-noyyal-riverine-black-cotton-karisal-and-wind-corridor-terroir"],
    },
    {
        "id": "AVN-07",
        "title": "Concept: Paruthi Pendir Widow Spinners & Kongu Cotton Cart Trade",
        "query": "Who were the Sangam paruthi pendir widow spinners working by small-lamp light, and how was Kongu cotton and cloth carried by Kangayam bullock-cart caravans along the Kongu Peruvazhi to the Palghat Gap, Muziris and Karur?",
        "expected_slugs": ["concept-sangam-paruthi-pendir-spinning-lore-and-kongu-cotton-cart-commerce"],
    },
    {
        "id": "AVN-08",
        "title": "Institution: Avinashi Carders' Guilds, Cotton Mandis & Regulated Markets",
        "query": "How was the Avinashi-Tiruppur cotton trade organised: carders' headmen fixing rates, commission-agent cotton mandis with beam scales, colonial double-roller ginning factories and bale presses, the 1933 regulated markets and today's cotton e-auctions?",
        "expected_slugs": ["institution-avinashi-traditional-cotton-ginners-guilds-and-noyyal-fiber-mandis"],
    },
]

# Supplementary probes for the place and text nodes (reported, not counted in the 8/8 gate).
SUPPLEMENTARY_QUERIES = [
    {
        "id": "AVN-S1",
        "title": "Place: Avinashi",
        "query": "Which Kongu Tevaram temple town between Coimbatore and Tiruppur, once called Tiruppukkoliyur, is where Sundarar made a crocodile give back a swallowed boy?",
        "expected_slugs": ["place-avinashi-ancient-kongunadu-paruthi-haven"],
    },
    {
        "id": "AVN-S2",
        "title": "Text: Purananuru & Narrinai on Paruthi Pendir",
        "query": "Which Sangam verses in Purananuru and Narrinai mention paruthi pendir panuval, aal il pendir spinning fine yarn, and carded cotton likened to white clouds?",
        "expected_slugs": ["text-sangam-purananuru-and-narrinai-on-paruthi-pendir-and-cloud-like-cotton-wool"],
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
    print("BENCHMARK: Ancient Tamil Avinashi Rainfed Cotton Ginning, Roller Churka & Sliver Drafting")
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
