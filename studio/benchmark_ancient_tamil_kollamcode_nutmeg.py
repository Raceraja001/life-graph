#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Kollamcode Nutmeg & Mace Spicery & Riverine Agroforestry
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
        "id": "NTM-01",
        "title": "Dioecious Myristica fragrans 1:8 Male-Female Ratio, Areca-Coconut Shade & Split Yellow-Peach Fruit",
        "query": "How do Kollamcode growers raise dioecious Myristica fragrans nutmeg trees in humid river valleys, planting grafted seedlings at one male to eight female (1:8), intercropping them beneath the shade of areca and coconut palms with continuous alluvial moisture, and harvesting the yellow-peach fruit only when the pericarp splits to reveal the scarlet-webbed nut?",
        "expected_slugs": [
            "technology-dioecious-nutmeg-orchard-husbandry-and-riverine-microclimatic-shading"
        ]
    },
    {
        "id": "NTM-02",
        "title": "Hand-Peeling Laciniate Aril, Board-Flattened Mace Blades, 10-15 Day Curing & Rattling Kernel",
        "query": "What post-harvest technique hand-detaches the laciniate scarlet aril (jathipathri) from the woody shell without tearing its lacy network, flattens the mace blades between wooden boards, cures them in shade and sun for 10-15 days until brittle amber-yellow, and dries the nutmeg seed until the kernel rattles loosely inside?",
        "expected_slugs": [
            "technology-scarlet-aril-mace-peeling-flattening-and-sun-curing-technology"
        ]
    },
    {
        "id": "NTM-03",
        "title": "Raised Bamboo-Slat Drying Beds, Wooden Testa-Cracking Mallets & Palm-Leaf Kottan Hampers",
        "query": "Which traditional nutmeg processing implements include raised perforated bamboo-slat drying beds, wooden mallets for gently cracking the hard testa shell without bruising the oval volatile kernel, and porous woven palm-leaf kottan hampers lined with aromatic dry leaves for transit?",
        "expected_slugs": [
            "artifact-perforated-drying-trays-seed-cracking-hammers-and-woven-nutmeg-hampers"
        ]
    },
    {
        "id": "NTM-04",
        "title": "Marbled Brown Endosperm with Vermiform Furrows & Golden-Orange Pine-Citrus Mace Blades",
        "query": "What do export-quality whole nutmeg kernels and mace blades look like: dense heavy oval nuts with marbled brown ruminate endosperm etched with vermiform furrows giving warm sweet aroma, alongside thin translucent golden-orange brittle mace blades with sharper pine-citrus peppery undertones?",
        "expected_slugs": [
            "artifact-glossy-shelled-brown-nutmeg-kernels-and-translucent-crimson-mace-blades"
        ]
    },
    {
        "id": "NTM-05",
        "title": "Myristicin, Elemicin & Safrole as CNS Sedatives, Carminatives and Antimicrobials",
        "query": "Which phenylpropanoids in nutmeg volatile oil, myristicin, elemicin and safrole, act on the central nervous system as sedatives and in excess cause intoxication via monoamine oxidase inhibition, while serving as carminatives and antimicrobials that explain Siddha pediatric and digestive use?",
        "expected_slugs": [
            "concept-myristicin-elemicin-volatile-phenylpropanoid-pharmacokinetics"
        ]
    },
    {
        "id": "NTM-06",
        "title": "Kollamcode-Thovalai-Neyyattinkara Alluvial Loam, >80% Humidity & 10-12% Volatile Oil",
        "query": "Why do nutmeg kernels from the southern tip of the Western Ghats around Kollamcode, Thovalai and the Neyyattinkara river basin accumulate 10-12 percent volatile essential oil: deep alluvial loams renewed by monsoon freshets, relative humidity above 80 percent year-round and mild temperatures?",
        "expected_slugs": [
            "concept-western-ghats-riverine-alluvial-terroir-and-high-essential-oil-content"
        ]
    },
    {
        "id": "NTM-07",
        "title": "Muziris, Vizhinjam & Colachel Ports, Yavana-Persian Ships and Aromatics for Gold Coin",
        "query": "Which ancient maritime trade under the Chera kings and Ay Vel chieftains brought Roman Yavana, Persian and West Asian merchants across the Arabian Sea to the ports of Muziris, Vizhinjam and Colachel to buy cinnamon, cloves and nutmeg in exchange for copper, glass and gold coins?",
        "expected_slugs": [
            "concept-chera-and-ay-spice-route-maritime-commerce-with-west-asian-traders"
        ]
    },
    {
        "id": "NTM-08",
        "title": "Kollamcode Border Town in Kanyakumari District at lat 8.2833 lng 77.1667",
        "query": "Which historic riverine border town on the southwestern tip of peninsular India in Kanyakumari district at lat 8.2833 lng 77.1667, beside the Kerala frontier near Neyyattinkara, is world-renowned for evergreen home gardens, spice groves and top-tier nutmeg and mace?",
        "expected_slugs": [
            "place-kollamcode-ancient-kanyakumari-nutmeg-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Kollamcode Nutmeg & Mace Spicery & Riverine Agroforestry")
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
