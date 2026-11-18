#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Kallakurichi / Kalrayan Foothills Wild Teakwood & Rosewood Hand-Carved Comb
(Maraseepu) Tooth Slotting & Herbal Oil Seasoning.

8 retrieval probes (KLK-01 .. KLK-08) against rag_chunks, spanning all six node categories
(technology, artifact, concept, institution, place, text); requires 8/8 Top-1.
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "KLK-01",
        "title": "Technology: Billet Cleaving & Fine-Tooth Saw Slotting",
        "query": "How does a Kallakurichi carver make a wooden comb from a rosewood or veppalai billet - riving it along the grain with a froe, planing the blank, marking the tooth pitch with a spacing stick, and hand-sawing parallel kerfs with a fine tenon saw for the coarse and fine sides of an eervali?",
        "expected_slugs": ["technology-hardwood-billet-cleaving-fine-tooth-saw-slotting-and-spine-shaping"],
    },
    {
        "id": "KLK-02",
        "title": "Technology: Neem-Sesame Oil Curing & Leaf Burnishing",
        "query": "Why are hand-sawn wooden combs soaked in hot sesame oil mixed with neem oil and then rubbed with rough sandpaper leaves, and how does this oil curing stop the fine teeth from splintering and keep wood borers away?",
        "expected_slugs": ["technology-neem-and-sesame-oil-immersion-curing-and-leaf-sandpaper-burnishing"],
    },
    {
        "id": "KLK-03",
        "title": "Artifact: Kallakurichi Maraseepu Combs & Nit-Pickers",
        "query": "What types of hand-carved wooden maraseepu combs are made in Kallakurichi - the eervali nit comb, wide-tooth detangler, handled comb and crescent bun comb - and how do you recognise a well-made rosewood comb?",
        "expected_slugs": ["artifact-kallakurichi-hand-carved-wooden-maraseepu-combs-and-nit-pickers"],
    },
    {
        "id": "KLK-04",
        "title": "Concept: Grain Orientation, Anti-Static Tribology & Tooth Deflection",
        "query": "Why must wooden comb teeth run along the grain given the anisotropic stiffness of cellulose and lignin, how does cantilever beam deflection limit tooth length and thickness, and why does a wooden comb not create static in hair like a plastic comb?",
        "expected_slugs": ["concept-lignocellulosic-grain-orientation-anti-static-hair-tribology-and-tooth-deflection"],
    },
    {
        "id": "KLK-05",
        "title": "Concept: Kalrayan Hills Timber & Gomukhi Basin Terroir",
        "query": "Which deciduous forest timbers of the Kalrayan Hills - Wrightia tinctoria, Dalbergia rosewood, teak, ebony - and what landscape of the Gomukhi and Manimukta rivers and monsoon climate supply and shape the Kallakurichi wood carvers?",
        "expected_slugs": ["concept-kallakurichi-kalrayan-hills-deciduous-timber-and-gomukhi-basin-terroir"],
    },
    {
        "id": "KLK-06",
        "title": "Institution: Comb Carvers' Guilds & Forest Timber Mandis",
        "query": "How do Kallakurichi comb carvers get their timber through Forest Department depot auctions and private timber yards, and how are family workshops, caste councils, trader advances, weekly markets and Poompuhar organised?",
        "expected_slugs": ["institution-kallakurichi-traditional-comb-carvers-guilds-and-forest-timber-mandis"],
    },
    {
        "id": "KLK-07",
        "title": "Place: Kallakurichi Nadunadu Woodcraft Haven",
        "query": "Which town at lat 11.73 lng 78.96 below the Kalrayan Hills near the Gomukhi dam, in the old Nadunadu region near Tirukoilur of the Malaiyaman chiefs, is famous for wood carving and temple cars?",
        "expected_slugs": ["place-kallakurichi-ancient-nadunadu-woodcraft-haven"],
    },
    {
        "id": "KLK-08",
        "title": "Text: Classical Corpus & Folklore on Hair Grooming and Oils",
        "query": "What do Sangam poems like Kurinjippattu, the Cilappatikaram account of Madhavi's toilette, Siddha hair oil traditions and Tamil proverbs and songs say about hair grooming, akil smoke, scented oils and the comb?",
        "expected_slugs": ["text-classical-tamil-corpus-and-folklore-on-maraseepu-hair-grooming-and-scented-oils"],
    },
]

# Supplementary probes for the remaining artifact and concept nodes (reported, not counted in the 8/8 gate).
SUPPLEMENTARY_QUERIES = [
    {
        "id": "KLK-S1",
        "title": "Artifact: Tenon Saws, Drawknives & Bench Clamps",
        "query": "What tools does a wooden comb carver use - thin brass-backed tenon saws with no set, a clock-spring eervali saw, froe, mallet, iron drawknife, scrapers and a wedged hardwood bench clamp - and how are the saws sharpened?",
        "expected_slugs": ["artifact-slender-tenon-saws-iron-drawknives-and-hardwood-bench-clamps"],
    },
    {
        "id": "KLK-S2",
        "title": "Concept: Marathatchar Guilds & Bridal Toilette Gift Lore",
        "query": "Who are the marathatchar wood-workers of the Kammalar Viswakarma community, and why is a carved rosewood comb with mirror and kumkum box given in the bride's seer varisai, along with beliefs about lending combs?",
        "expected_slugs": ["concept-traditional-marathatchar-wood-turners-guilds-and-bridal-toilette-gift-lore"],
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
    print("BENCHMARK: Ancient Tamil Kallakurichi Maraseepu Wooden Comb Slotting & Oil Seasoning")
    print(f"Model: {MODEL_NAME} | Dimension: 1024 | Total Queries: {len(BENCHMARK_QUERIES)}")
    print("=" * 80)

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    passed = sum(run_probe(cur, item) for item in BENCHMARK_QUERIES)
    total = len(BENCHMARK_QUERIES)

    print("-" * 80)
    print("Supplementary (tools / guild-lore) probes:")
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
