#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Athangudi Handmade Floor Tile (Kannaadi Tharai Kal) Glass-Plate Stenciling, Mineral Pigment Pouring & Hydraulic Curing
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
        "id": "ATG-01",
        "title": "Face-Down Unfired Pour on Oiled Glass, Freehand Brass Stencil Cells & the Vertical Lift",
        "query": "How is an Athangudi kannaadi tharai kal made face-down on an oiled sheet of glass inside an iron frame, with each cell of a brass stencil filled by hand from a cup of white cement and mineral oxide pigment slurry, the stencil lifted straight up, a dry sprinkle of cement and sand dusted on, and a stiff river sand backfill hand-tamped, never kiln-fired?",
        "expected_slugs": [
            "technology-glass-mold-mineral-pigment-slurry-stenciling-and-hydraulic-curing"
        ]
    },
    {
        "id": "ATG-02",
        "title": "Thotti Submersion of Green Tiles and Umi Paddy Husk Burnishing Instead of Acid",
        "query": "Why are day-old green Athangudi tiles kept fully submerged in a brick thotti water tank for three to seven days and rack-cured for twenty-one days, and why is the laid floor rubbed dry with silica-rich paddy husk umi instead of acid washing or machine grinding to remove cement haze and efflorescence?",
        "expected_slugs": [
            "technology-rice-husk-dry-rubbing-and-water-tank-submersion-hardening"
        ]
    },
    {
        "id": "ATG-03",
        "title": "Modular Field, Border and Corner Tiles, Lotus and Star Motifs, and the Stencil as Workshop Capital",
        "query": "What are the formats, modular field, border and corner tile sets, Victorian star and Tamil lotus kolam motifs, oxblood ochre bottle-green palette of Athangudi encaustic tiles, and how is the soldered brass strip stencil that holds each pattern made and valued as the workshop's catalogue?",
        "expected_slugs": [
            "artifact-athangudi-geometric-floral-patterned-encaustic-tiles-and-brass-stencils"
        ]
    },
    {
        "id": "ATG-04",
        "title": "Hydration Chemistry: C-S-H Gel Entombing Inert Iron and Chromium Oxides",
        "query": "What cement chemistry explains an unfired tile: alite and belite hydrating to calcium silicate hydrate gel, portlandite and ettringite that entomb alkali-stable haematite, goethite and chromium oxide pigments below ten percent loading, and a dry sprinkle lowering the water-cement ratio so colour coat and backfill leave no cold joint?",
        "expected_slugs": [
            "concept-hydraulic-cement-sand-matrix-crystallization-and-oxide-pigment-interfacial-bonding"
        ]
    },
    {
        "id": "ATG-05",
        "title": "Family Tile Units, Women Pourers, Square-Foot Orders and Machine-Made Imitations",
        "query": "How are the small family-run tile units around Athangudi near Karaikudi organised today, with women pourers, a master keeping the stencils, made-to-order sales by the square foot to architects and heritage hotels, and pressures from vitrified tiles, machine-pressed copies sold under the Athangudi name and labour shortage?",
        "expected_slugs": [
            "institution-athangudi-traditional-tile-makers-guilds-and-chettinad-artisan-workshops"
        ]
    },
    {
        "id": "ATG-06",
        "title": "Athangudi at 10.1700 / 78.7800 in Karaikudi Taluk and the Athangudi Palace",
        "query": "Which Chettinad Nagarathar village at lat 10.1700 lng 78.7800 in Karaikudi taluk of Sivaganga district, with a grid of mansion streets and the Lakshmi House palace of Burma teak and Belgian glass, gave its name to the hand-poured cement floor tile and lies in the UNESCO tentative-list Chettinad landscape?",
        "expected_slugs": [
            "place-athangudi-ancient-chettinad-tile-haven"
        ]
    },
    {
        "id": "ATG-07",
        "title": "Puhar Vanikar, the Ainnurruvar of Ayyavole, the Nine Nagarathar Koils and Inherited Stencils",
        "query": "How does the long Tamil tradition of merchant patronage, from the vanikar of Puhar and the Ainnurruvar, Manigramam and Nanadesi merchant bodies to the nine Nagarathar temple clans of Ilayathangudi, Pillayarpatti and Velangudi, frame hereditary stapathi, Achari and tile-maker lineages who pass brass stencils from father to son?",
        "expected_slugs": [
            "concept-classical-to-colonial-chettinad-merchant-craft-guilds-and-artisan-lineage-lore"
        ]
    },
    {
        "id": "ATG-08",
        "title": "No Ancient Treatise: Nagarathar Account Books, The Chettiar Heritage, Mayamata and Workshop Sayings",
        "query": "What written and oral sources record Athangudi tilemaking, given there is no classical Tamil treatise on cement tiles: Nagarathar account books and muhurtham records, Rudner and The Chettiar Heritage, Mayamata and Manasara vastu lore framing the mansions, and workshop sayings like never let the sun see a green tile?",
        "expected_slugs": [
            "text-chettinad-architectural-chronicles-and-traditional-athangudi-tilemaking-lore"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Athangudi Handmade Floor Tile (Kannaadi Tharai Kal) Glass-Plate Stenciling, Mineral Pigment Pouring & Hydraulic Curing")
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
