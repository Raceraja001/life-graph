#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Avaram Senna Auriculata Tannery, Botanical Skin Therapeutics & Palar Leather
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
        "id": "AVR-01",
        "title": "Avaram Bark Stripping, Edge-Runner Crushing, Leach Pits & Counter-Current Liquor Vats",
        "query": "Which tanning technology strips mature bark from wild Senna auriculata Avaram shrubs, crushes it under bullock-drawn granite edge-runner rollers, leaches the condensed tannins in wooden or masonry leach pits, and advances limed dehaired pelts through counter-current liquor vats from weak to strong liquor to form polyphenol-collagen crosslinks in pale supple light-fast leather?",
        "expected_slugs": [
            "technology-avaram-bark-extraction-vegetable-tanning-and-collagen-crosslinking"
        ]
    },
    {
        "id": "AVR-02",
        "title": "Dawn-Plucked Avarampoo, Shade-Drying, Kashayam & Nalangu Maavu",
        "query": "How are golden Avarampoo flowers of Senna auriculata plucked at dawn, shade-dried on palm mats to preserve flavonoid glycosides, boiled into Avarampoo Kashayam decoction and tea for blood sugar, and micro-ground with Kasthuri Manjal wild turmeric and Pasi Payaru green gram into Nalangu Maavu cooling skin powder?",
        "expected_slugs": [
            "technology-avaram-poo-golden-blossom-drying-decoction-and-skin-formulation"
        ]
    },
    {
        "id": "AVR-03",
        "title": "Madras Calf, East India Goat Morocco, Uravu Kathi & Brickwork Vats",
        "query": "What tannery artifacts include export-grade Madras calfskins and East India goat Morocco leather with pale cream colour, fine grain and velvety drape for bookbinding and gloves, thick leather work aprons, crescent-bladed Uravu Kathi fleshing knives, slickers, fleshing beams and deep brickwork soaking vats?",
        "expected_slugs": [
            "artifact-tanned-morocco-calf-hides-leather-aprons-and-tanning-vats"
        ]
    },
    {
        "id": "AVR-04",
        "title": "Palmyra-Leaf Petal Pouches, Maruthuva Paanai & Sandalwood Rose-Water Pastes",
        "query": "What household herbal objects include dried avaram petal powder in porous palmyra-leaf pouches, round-bellied earthenware Maruthuva Paanai decoction pots simmered on a low wood fire, and avaram flower pastes blended with sandalwood and rose water to cure body odour and prickly heat Verkuru?",
        "expected_slugs": [
            "artifact-avaram-herbal-powder-kashayam-infusion-pots-and-cooling-pastes"
        ]
    },
    {
        "id": "AVR-05",
        "title": "Proanthocyanidin Catechol Hydrogen Bonding & Protease Denaturation",
        "query": "What biochemical concept explains how proanthocyanidin and catechol condensed tannins of flavan-3-ol units hydrogen-bond and hydrophobically stack with lysine, arginine and hydroxyproline residues of collagen, and precipitate and denature bacterial proteases and collagenases so the skin matrix becomes immune to putrefaction?",
        "expected_slugs": [
            "concept-polyphenolic-condensed-tannin-chemistry-and-microbial-rot-inhibition"
        ]
    },
    {
        "id": "AVR-06",
        "title": "Madhumegam Polyuria, Alpha-Glucosidase Inhibition & Beta-Cell Protection",
        "query": "Which Siddha medical concept treats Madhumegam honey-urine polyuria and diabetes mellitus with avaram flower preparations through alpha-glucosidase and alpha-amylase inhibition, antioxidant protection of pancreatic beta cells, and cooling of aggravated Pitham humour as a Kayakalpa rejuvenative herb?",
        "expected_slugs": [
            "concept-siddha-madhumegam-sugar-metabolism-regulation-and-cooling-kayakalpam"
        ]
    },
    {
        "id": "AVR-07",
        "title": "Ear-Shaped Stipules, Deep Taproots, Red Gravel Scrub & Year-Round Golden Bloom",
        "query": "What botanical concept describes Senna auriculata of the Caesalpiniaceae with ear-shaped auricle stipules, surviving dry thorn scrub and red gravel wastelands with deep taproots and nitrogen-enriching roots, and blooming continuously year-round so the arid wilderness glows like scattered gold?",
        "expected_slugs": [
            "concept-mullai-scrub-jungle-botany-and-golden-avaram-phenology-in-arid-tracts"
        ]
    },
    {
        "id": "AVR-08",
        "title": "Ranipet Queen's Town on the Northern Palar Bank Facing Arcot",
        "query": "Which town at lat 12.9249 lng 79.3308, the Queen's Town on the northern bank of the Palar River facing Arcot, founded by the Nawab of Arcot in honour of the Rani of Gingee, became the epicentre of Indian vegetable leather tanning and wild avaram bark commerce?",
        "expected_slugs": [
            "place-ranipet-ancient-palai-avaram-senna-and-tanning-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Avaram Senna Auriculata Tannery, Botanical Skin Therapeutics & Palar Leather")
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
