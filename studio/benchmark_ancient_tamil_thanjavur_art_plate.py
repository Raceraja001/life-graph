#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Thanjavur Repousse Metal Art Plate (Thanjavur Thattu) Tri-Metal Sheet
Layering, Brass-Silver Relief Chasing & Pitch-Bed Embossing.

8 retrieval probes (TAP-01 .. TAP-08) against rag_chunks, spanning all six node categories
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
        "id": "TAP-01",
        "title": "Technology: Tri-Metal Layering & Arakku Pitch-Bed Backing",
        "query": "How is a Thanjavur art plate assembled from a brass base, a copper medallion and silver foils, what goes into the arakku pitch bed of tree resin, brick dust and castor oil, and how are the embossed pieces crimped into grooves in the brass without solder?",
        "expected_slugs": ["technology-tri-metal-sheet-layering-and-pitch-bed-tree-resin-backing"],
    },
    {
        "id": "TAP-02",
        "title": "Technology: Silver Repousse Punching & Micro-Chasing",
        "query": "What is the step-by-step sequence a Thanjavur chaser follows to raise a deity figure in silver sheet - tracing the outline, bossing out from the back with round punches, flipping and chasing eyes and jewellery from the front, matting the background, and annealing with a blowtorch between rounds?",
        "expected_slugs": ["technology-silver-sheet-repousse-punching-and-micro-chasing-embossing"],
    },
    {
        "id": "TAP-03",
        "title": "Artifact: Thanjavur Brass-Silver-Copper Art Plates & Medallions",
        "query": "What does a finished GI Thanjavur art plate look like, what deity and temple designs and plate types exist, how do you judge its quality, and why is it given as an honour gift with a ponnadai shawl?",
        "expected_slugs": ["artifact-thanjavur-repousse-brass-silver-copper-art-plates-and-iconic-medallions"],
    },
    {
        "id": "TAP-04",
        "title": "Concept: Plastic Deformation, Work Hardening & Annealing",
        "query": "Why does silver and copper sheet become hard and crack under repeated hammering, and how do dislocations, strain hardening, recrystallization temperature and grain growth explain the chase-and-anneal cycle used in repousse?",
        "expected_slugs": ["concept-ductile-metal-plastic-deformation-work-hardening-and-annealing-metallurgy"],
    },
    {
        "id": "TAP-05",
        "title": "Concept: Maratha Court Patronage & Cauvery Delta Terroir",
        "query": "How did the Bhonsle Maratha kings of Thanjavur, especially Serfoji II with his palace karkhanas, and the paddy surplus of the Cauvery delta support metal crafts in a region with no metal ores of its own?",
        "expected_slugs": ["concept-thanjavur-maratha-royal-court-patronage-and-cauvery-alluvial-metalcraft-terroir"],
    },
    {
        "id": "TAP-06",
        "title": "Institution: Art-Plate Makers' Guilds & Handicraft Societies",
        "query": "How is Thanjavur art plate production organised today - family pattarai workshops on piece-rate wages, handicraft cooperative societies, Poompuhar and the GI authorised-user system - and what pressures do the makers face?",
        "expected_slugs": ["institution-thanjavur-traditional-art-plate-makers-guilds-and-handicraft-societies"],
    },
    {
        "id": "TAP-07",
        "title": "Place: Thanjavur Art-Plate Haven",
        "query": "Which Cauvery delta town at lat 10.78 lng 79.13, Chola capital and home of the Brihadeeswara temple, is the centre of the art plate craft, and where in the town are its workshops and shops?",
        "expected_slugs": ["place-thanjavur-ancient-cholanadu-art-plate-haven"],
    },
    {
        "id": "TAP-08",
        "title": "Text: Modi Records & Palace Epigraphs on Royal Metal Gifts",
        "query": "What do the Thanjavur Maratha Modi documents in the Saraswathi Mahal Library and the Brihadeeswara inscriptions tell us about palace metal workshops, artisans' wages, silver purchases and royal gifts?",
        "expected_slugs": ["text-maratha-modi-records-and-thanjavur-palace-epigraphs-on-metal-chasing-royal-gifts"],
    },
]

# Supplementary probes for the remaining artifact and concept nodes (reported, not counted in the 8/8 gate).
SUPPLEMENTARY_QUERIES = [
    {
        "id": "TAP-S1",
        "title": "Artifact: Steel Chasing Punches & Pitch/Lead Bossing Blocks",
        "query": "How do Thanjavur chasers make and harden their own steel pori-uli punches, what kinds of punches and hammers do they use, and what are asphalt pitch trays and lead bossing blocks for?",
        "expected_slugs": ["artifact-hardened-steel-chasing-punches-and-asphalt-pitch-lead-bossing-blocks"],
    },
    {
        "id": "TAP-S2",
        "title": "Concept: Kammalar-Viswakarma Guilds & Serfoji Court Lore",
        "query": "Who are the Kammalar Viswakarma artisans and their five crafts, what rituals do they keep, and what stories link Raja Serfoji to the founding of the art plate craft?",
        "expected_slugs": ["concept-kammalar-viswakarma-metal-artisan-guilds-and-raja-serfoji-court-lore"],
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
    print("BENCHMARK: Ancient Tamil Thanjavur Repousse Art Plate (Thanjavur Thattu) Tri-Metal Chasing")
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
