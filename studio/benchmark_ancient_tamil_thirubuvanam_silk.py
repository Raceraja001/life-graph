#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Thirubuvanam Heavy Filature Silk Saree Weaving & Pure Silver-Gilt Zari Jacquard (Thirubuvanam Pattu)
Eight Top-1 probes (TRB-01..TRB-08) covering every category of the Batch 76 Corpus 1 nodes.
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "TRB-01",
        "title": "Filature 20/22 Denier Warp, Organzine-Style High Twist and Soapnut Degumming Before the Pit Loom",
        "query": "How do Thirubuvanam pattu weavers prepare filature-reeled 20/22 denier mulberry silk as a two-ply organzine-style high-twist warp, degum the hanks in a near-boiling soapnut poovanthi kottai and soda ash bath until they lose 20-25 percent weight, street-warp and starch-size it, and weave it on a kuzhi-thari pit loom with a punched-card jacquard and fly shuttle?",
        "expected_slugs": ["technology-high-twist-mulberry-filature-degumming-and-pit-loom-jacquard-weaving"]
    },
    {
        "id": "TRB-02",
        "title": "Three-Shuttle Korvai, Pallu Korvai Warp Tying and the Two-Sided Pallu with Fold Memory",
        "query": "In a Thirubuvanam saree, how do two weavers hand-loop body and border wefts with three shuttles to make a solid korvai border, tie a separate pallu-coloured warp end by end in pallu korvai, bind zari floats so the irandu-pakkam pallu is tidy on the reverse, and why does the saree hold crisp lustrous fold memory?",
        "expected_slugs": ["technology-double-sided-pallu-folding-and-solid-border-korvai-interlocking"]
    },
    {
        "id": "TRB-03",
        "title": "GI Saree Weight, Surat Silver Badla Zari on Red Silk Core, and Rudraksham-Mayil-Manga Motifs",
        "query": "What makes a GI-registered Thirubuvanam pattu pudavai weigh 600-900 grams, how is its pure zari made of flattened silver badla wound on a red silk core and gold electroplated, how do buyers scrape-test it, and what do its rudraksham, mayil peacock, manga mango, annam and yazhi motifs signify?",
        "expected_slugs": ["artifact-thirubuvanam-heavy-luster-silk-sarees-and-pure-silver-gilt-zari-motifs"]
    },
    {
        "id": "TRB-04",
        "title": "Sericin Hydrolysis Plateau, Hard-Water Lime Soaps and Twist-Ply Tenacity",
        "query": "Why does alkaline hydrolysis of serine-rich sericin from fibroin beta-sheet brins follow a fast-then-plateau curve set by temperature, pH, time and water hardness, why does over-degumming fibrillate silk, and how do two-ply twist and high ends-per-centimetre warp density raise tenacity and bending stiffness in Thirubuvanam silk?",
        "expected_slugs": ["concept-sericin-protein-removal-kinetics-and-high-density-warp-tensile-strength"]
    },
    {
        "id": "TRB-05",
        "title": "Sarabha Kampa-hara Lore, the Royal Grant Story and the Saurashtra Route via Devagiri",
        "query": "Is the story that a Chola king granted Thirubuvanam weavers house sites to weave silk for Kampaharesvara documented or community lore, and how did Sourashtra-speaking Pattunulkarar weavers migrate from Gujarat through Devagiri and Vijayanagara to settle under Nayak and Maratha kings near the Sarabha shrine?",
        "expected_slugs": ["concept-kampaharesvara-temple-weavers-guilds-and-saurashtra-artisan-migration-lore"]
    },
    {
        "id": "TRB-06",
        "title": "The 1951 Society: Centralised Dyeing, Home Pit Looms, Piece Rates and the GI Application",
        "query": "How does the Thirubuvanam Silk Handloom Weavers' Co-operative Production and Sale Society, founded around 1951, buy silk and Surat zari in bulk, centralise dyeing and card design, issue warps to members weaving at home, pay piece rates, inspect zari content, sell through Co-optex, and fight powerloom copies after applying for the GI?",
        "expected_slugs": ["institution-thirubuvanam-traditional-silk-handloom-weavers-cooperatives-and-societies"]
    },
    {
        "id": "TRB-07",
        "title": "Thirubuvanam at 10.9800 / 79.4300 on the Kumbakonam-Mayiladuthurai Road",
        "query": "Which Thiruvidaimarudur taluk town at lat 10.9800 lng 79.4300, about 8 km east of Kumbakonam on the Kumbakonam-Mayiladuthurai road, has mada veedhis around a Chola temple, long terraced weavers' houses with front-room pit looms and warps stretched along the lanes at dawn, and a GI silk saree society showroom?",
        "expected_slugs": ["place-thirubuvanam-ancient-cholanadu-silk-haven"]
    },
    {
        "id": "TRB-08",
        "title": "Tari-Irai, Pattadai-Nulayam, Kaikkolar Regiments and the Missing Thirubuvanam Weavers' Grant",
        "query": "What do South Indian Inscriptions and the Annual Reports on Epigraphy say about pattu nool, Kaikkolar regiments turning temple weavers, tari-irai and pattadai-nulayam loom dues as silk tithes, and why does no published Thirubuvanam inscription name its weavers, leaving Maratha Modi records and Thanjavur gazetteers as the first documentation?",
        "expected_slugs": ["text-epigraphical-records-and-chola-inscriptions-on-pattu-nool-kaikkolar-and-silk-tithes"]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Thirubuvanam Heavy Filature Silk Saree Weaving & Pure Silver-Gilt Zari Jacquard (Thirubuvanam Pattu)")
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
