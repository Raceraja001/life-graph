#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Agastyampalli / Vedaranyam Marine Saltern Solar Fractional
Crystallization & Hard-Grain Salt Piling (Agastyampalli Alam).

8 retrieval probes (AGS-01 .. AGS-08) against rag_chunks; requires 8/8 Top-1.
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "AGS-01",
        "title": "Technology: Tidal-Lagoon Intake & Condenser Step-Evaporation",
        "query": "How do Agastyampalli and Vedaranyam salt-makers let Palk Strait spring-tide and Great Vedaranyam Swamp lagoon water in through a wooden madai sluice into a reservoir, step it through clay-bunded condenser beds from 3 to 25 degrees Baume judged by the floating-egg test, and then charge and sluice the crystallizer pans?",
        "expected_slugs": ["technology-tidal-lagoon-intake-condenser-step-evaporation-and-crystallizer-sluicing"],
    },
    {
        "id": "AGS-02",
        "title": "Technology: Clay-Bed Tamping & Marakkal Mound Stacking",
        "query": "How is the Agastyampalli crystallizer floor rebuilt after the monsoon by buffalo puddling, parambu levelling and beating with wooden kottan tampers, and how is the scraped salt measured by the marakkal and built into palm-thatched conical uppu kuvial mounds on raised medai platforms?",
        "expected_slugs": ["technology-hard-clay-bed-tamping-and-wooden-marakkal-salt-mound-stacking"],
    },
    {
        "id": "AGS-03",
        "title": "Artifact: Translucent Kal Uppu Crystals & Conical Heaps",
        "query": "Describe the finished hard translucent Vedaranyam kal uppu grain, its cubic hopper crystals, 95-98% sodium chloride purity and grades like adi uppu, periya kal uppu and mound-aged pazhaya uppu, and the white thatched conical salt heaps along the Vedaranyam-Kodiakkarai road.",
        "expected_slugs": ["artifact-sun-crystallized-translucent-sea-salt-crystals-and-conical-salt-heaps"],
    },
    {
        "id": "AGS-04",
        "title": "Artifact: Parambu Scraping Boards & Bamboo Brine Shovels",
        "query": "What iron-free hand tools do Agastyampalli salt workers use: the parambu wooden scraping board of palmyra or poovarasu wood on a long bamboo handle, the iraivai swing basket, bamboo thoduppu scoops and picottah for lifting brine, palm koodai baskets and kaavadi poles?",
        "expected_slugs": ["artifact-wooden-salt-scraping-boards-and-bamboo-brine-transfer-shovels"],
    },
    {
        "id": "AGS-05",
        "title": "Concept: Fractional Halite, Gypsum & Bittern Chemistry",
        "query": "In the Agastyampalli alam, what is the Usiglio precipitation sequence by Baume degree, with calcium carbonate first, gypsum dropping out between 12 and 25 Be in the condensers, the 25.7 to 28.5 Be halite window for pure sodium chloride, and why hygroscopic magnesium kasappu neer bitterns above 29 Be must be drained?",
        "expected_slugs": ["concept-fractional-halite-precipitation-gypsum-separation-and-bitterns-drainage-chemistry"],
    },
    {
        "id": "AGS-06",
        "title": "Concept: Vedaranyam Lagoon, Wind & Tidal-Swamp Terroir",
        "query": "What coastal terroir at Point Calimere where the delta coast turns into the microtidal Palk Strait, with the Great Vedaranyam Swamp, Muthupet lagoon mangroves, the Ramsar wetland, kachaan westerly land winds, north-east monsoon rain, cyclone Gaja and flamingos in the pans, suits Agastyampalli salt-making?",
        "expected_slugs": ["concept-agastyampalli-vedaranyam-coastal-lagoon-wind-regime-and-tidal-swamp-terroir"],
    },
    {
        "id": "AGS-07",
        "title": "Concept: Umanar Salt Caravan Routes & Chola Salt Tolls",
        "query": "Along which routes did Umanar bullock-cart caravans carry Vedaranyam coast salt inland to Tiruvarur, Thanjavur and Pattukkottai for paddy, and how did Chola levies on alam salt pans, sungam toll posts, Kulottunga I as sungam thavirtha Cholan and finally the 1930 Rajaji salt march to Vedaranyam tax and contest this salt trade?",
        "expected_slugs": ["concept-sangam-umanar-salt-caravan-routes-and-chola-salt-toll-inscriptions"],
    },
    {
        "id": "AGS-08",
        "title": "Institution: Salt-Pan Owners' Guilds & Chola Alam Superintendents",
        "query": "How were Agastyampalli salt pans governed by alam udaiyaar owner collectives sharing creek sluice water and channel dredging, worker gangs paid in marakkal of salt, Chola revenue officials measuring salt publicly at the mound, temple endowments and later the Madras Salt Department and cooperatives?",
        "expected_slugs": ["institution-agastyampalli-traditional-salt-pan-owners-guilds-and-chola-alam-superintendents"],
    },
]

# Supplementary probes for the place and text nodes (reported, not counted in the 8/8 gate).
SUPPLEMENTARY_QUERIES = [
    {
        "id": "AGS-S1",
        "title": "Place: Agastyampalli",
        "query": "Which salt-pan village at lat 10.36 lng 79.84 between Vedaranyam and Kodiakkarai in Nagapattinam district is named after the sage Agastya and linked to the 1930 Vedaranyam Salt Satyagraha?",
        "expected_slugs": ["place-agastyampalli-ancient-chola-salt-haven"],
    },
    {
        "id": "AGS-S2",
        "title": "Text: Natrinai & Pattinappalai on Alams and Salt-Measuring Girls",
        "query": "What do Natrinai Neithal poems, the Akananuru 140 salt-selling Umanar girl and Pattinappalai on Puhar customs officers say about coastal salt pans and the women who measured salt?",
        "expected_slugs": ["text-sangam-natrinai-and-pattinaappalai-on-coastal-alams-and-salt-measuring-girls"],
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
    print("BENCHMARK: Ancient Tamil Agastyampalli Alam Solar Fractional Crystallization & Salt Piling")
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
