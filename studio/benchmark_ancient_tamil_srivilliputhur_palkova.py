#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Srivilliputhur Buffalo Milk Caramelization (Palkova),
Open-Hearth Brass Pan Scraping & Dairy Pyrotechnics.

8 retrieval probes (SPK-01 .. SPK-08) against rag_chunks; requires 8/8 Top-1.
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "SPK-01",
        "title": "Technology: High-Fat Buffalo Milk Reduction on the Woodfire Aduppu",
        "query": "How do Srivilliputhur palkova makers boil down same-morning high-fat Murrah buffalo milk in 10-20 litre batches over a clay aduppu hearth fired with cashew-wood and tamarind logs, controlling foam and fire stages until it reaches the thick basundi stage with large plopping bubbles?",
        "expected_slugs": ["technology-high-fat-buffalo-milk-reduction-and-open-hearth-woodfire-simmering"],
    },
    {
        "id": "SPK-02",
        "title": "Technology: Continuous Thuzhavi Scraping & Late Sugar Granulation",
        "query": "In the finishing stage of Srivilliputhur palkova, how is the brass vaanali bottom scraped continuously with a flat thuzhavi, when is fine white cane sugar added to the thickened milk, and how do the granular texture and pan-leaving end point develop?",
        "expected_slugs": ["technology-continuous-brass-kadai-scraping-and-granular-sugar-crystallization"],
    },
    {
        "id": "SPK-03",
        "title": "Artifact: GI-Tagged Granular Caramel-Tan Palkova",
        "query": "What does GI-tagged Srivilliputtur Palkova look and taste like as a finished sweet: soft caramel-tan granular lumps with a butter gloss sold loose by weight on the Andal temple car streets, its moisture, fat and sugar content, shelf life, and how it differs from doodh peda, kalakand and Dharwad pedha?",
        "expected_slugs": ["artifact-srivilliputhur-granular-caramelized-palkova-and-butter-sheened-confections"],
    },
    {
        "id": "SPK-04",
        "title": "Artifact: Heavy Brass Vaanali Pans & Iron Thuzhavi Scrapers",
        "query": "Describe the heavy thick-bottomed brass vaanali pans 55-80 cm wide with ring handles used for palkova, why brass is preferred over cast iron, how they are scoured with tamarind and tinned by kalaiyar, and the long-handled flat iron thuzhavi scrapers forged by kollar blacksmiths.",
        "expected_slugs": ["artifact-thick-heavy-bottomed-brass-vanali-pans-and-flat-iron-scraping-thuzhavis"],
    },
    {
        "id": "SPK-05",
        "title": "Concept: Maillard Browning & Milk-Fat Globule Coalescence",
        "query": "What dairy chemistry makes reduced milk turn tan and release a ghee sheen in palkova: lactose-lysine Maillard browning via Amadori products, furosine and HMF to melanoidins, rupture of the milk-fat globule membrane and coalescence into free fat, and lactose crystallization at intermediate water activity?",
        "expected_slugs": ["concept-maillard-reaction-lactose-caramelization-and-fat-globule-coalescence-thermodynamics"],
    },
    {
        "id": "SPK-06",
        "title": "Concept: Western Ghats Rainshadow Pastoral Dairy Terroir",
        "query": "How does the Western Ghats foothill rainshadow setting of Srivilliputhur below the Megamalai tiger reserve, with north-east monsoon rains, spear-grass grazing, paddy straw and gingelly cake fodder, Murrah and Pulikulam herds and the Margazhi-Thai high-fat milk flush, shape the local dairy terroir?",
        "expected_slugs": ["concept-srivilliputhur-western-ghats-rainshadow-pastoral-dairy-terroir"],
    },
    {
        "id": "SPK-07",
        "title": "Concept: Andal's Vow of Butter & Akkaravadisil and Temple Prasadam",
        "query": "What is Andal's Nachiyar Thirumozhi vow of a hundred vessels of butter and a hundred vessels of akkaravadisil to the Lord of Thirumaliruncholai, how did Ramanuja fulfil it and become Kovil Annan, and how is the Koodaravalli ghee milk-rice offering celebrated at the Srivilliputhur temple madappalli?",
        "expected_slugs": ["concept-andal-nachiyar-thirumozhi-dairy-offerings-and-temple-prasadam-culinary-lore"],
    },
    {
        "id": "SPK-08",
        "title": "Institution: Konar Pastoralists, Milk Cooperative & Sweetmeat Trade",
        "query": "How is Srivilliputhur's palkova trade organized: Konar Idaiyar pastoralists and smallholder milk producers, the Srivilliputhur milk producers' cooperative society under Aavin with fat-SNF testing that applied for the GI, car-street family sweet shops with kova masters, and vendors selling on Madurai-Sengottai buses and trains?",
        "expected_slugs": ["institution-srivilliputhur-traditional-dairy-pastoralists-cooperatives-and-sweetmeat-mandis"],
    },
]

# Supplementary probes for the place and text nodes (reported, not counted in the 8/8 gate).
SUPPLEMENTARY_QUERIES = [
    {
        "id": "SPK-S1",
        "title": "Place: Srivilliputhur",
        "query": "Which Virudhunagar temple town at lat 9.51 lng 77.63 at the foot of the Western Ghats, birthplace of Periyalvar and Andal, has the rajagopuram used as the Tamil Nadu state emblem and is famous for palkova?",
        "expected_slugs": ["place-srivilliputhur-ancient-pandya-palkova-haven"],
    },
    {
        "id": "SPK-S2",
        "title": "Text: Sangam Mullai Corpus & Bhakti Dairy Hymns",
        "query": "What do the Tolkappiyam Mullai thinai, Mullaippattu, Kalithokai Mullaikkali, Kuruntokai 167 and Periyalvar's songs of child Krishna stealing butter say about cowherds, milk, curd and butter in Tamil literature?",
        "expected_slugs": ["text-sangam-mullai-pastoral-corpus-and-bhakti-hymns-on-milk-reduction-and-confections"],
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
    print("BENCHMARK: Ancient Tamil Srivilliputhur Palkova Buffalo Milk Caramelization & Brass Pan Scraping")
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
