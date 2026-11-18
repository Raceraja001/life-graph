#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Kallidaikurichi Black Gram (Ulundu) Appalam Dough Kneading, Stone-Rolling & Sun-Drying Craft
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
        "id": "KLD-01",
        "title": "Dehulled Black Gram Stone-Milling, Appala Karam Alkaline Salt Infusion & Wooden Mallet Pounding on Granite",
        "query": "How do Kallidaikurichi households on the Tamirabarani make appalam dough: sun-drying split dehulled white urad, stone-milling it to talc-fine ulunthu maavu and sieving it, wetting it stiff with soft river water carrying rock salt and appala karam alkaline sodium carbonate once leached from uvar mann and plant ash, then beating it for up to an hour with a heavy wooden mallet on a granite kottu-kallu until it turns glossy, elastic and stringy?",
        "expected_slugs": ["technology-dehulled-black-gram-milling-alkaline-ash-infusion-and-mallet-pounding"]
    },
    {
        "id": "KLD-02",
        "title": "Micro-Thin Rolling-Pin Sheeting, Muslin Cloth Spreading, Indoor Shadow Moisture Equalization & Stone-Weighted Stacking",
        "query": "What is the rolling and drying procedure that turns pounded urad dough balls into appalams: rolling each with a slender wooden appala kuzhavi on an oiled palagai board to a translucent circle under a millimetre thick, laying the discs on spread muslin or old veshti cloth, drying them slowly in indoor shade and on thinnai verandahs so moisture equalizes from core to rim without curling or cracking, finishing in mild morning sun to twelve to sixteen percent moisture, and pressing counted bundles flat under a board and heavy stone?",
        "expected_slugs": ["technology-heavy-stone-rolling-muslin-sheeting-and-shadow-drying-stabilization"]
    },
    {
        "id": "KLD-03",
        "title": "Translucent Thin Circular Black Gram Appalams, Pepper Appalams & Hot Sesame Oil Fried Puffed Crisps",
        "query": "What grades of finished Kallidaikurichi appalam are sold, from the small daily appalam to the wide plate thattu appalam for wedding feasts, plain white, milagu pepper and seeraga cumin varieties counted into bundles of twenty-five to a hundred, how does a good raw disc look against the light, and how does it blister and puff within two or three seconds in smoking-hot gingelly oil into a shattering crisp eaten with sambar, rasam and curd rice on the banana leaf?",
        "expected_slugs": ["artifact-translucent-thin-circular-black-gram-appalams-and-fried-crisps"]
    },
    {
        "id": "KLD-04",
        "title": "Wooden Dough-Pounding Mallets, Polished Granite Kottu-Kallu Blocks, Appala Kuzhavi Rolling Pins & Drying Cloths",
        "query": "What tools make up an appalam household's kit: the heavy tamarind, vaagai or iluppai wood kottapuli mallet with its iron ring, the low granite kottu-kallu block worn glass-smooth and dark with oil that must never shed grit, the turned teak appala kuzhavi and palagai board each woman keeps for her own hand, the thirugai quern, brass-mesh sieves and muram winnowing tray, the muslin drying cloths and the plank-and-stone bundle press?",
        "expected_slugs": ["artifact-wooden-dough-pounding-mallets-and-polished-granite-kottu-kallu-blocks"]
    },
    {
        "id": "KLD-05",
        "title": "Black Gram Arabinogalactan Mucilage & Protein Gelation, Alkaline Swelling and Saponification, and Hot-Oil Steam Puffing Physics",
        "query": "What is the food chemistry and physics of why only Vigna mungo makes a true papad: arabinogalactan mucilage and globulin proteins forming a viscoelastic film network under pounding, sodium carbonate raising pH to nine or ten to swell and solubilize the proteins with only minor saponification of the lean lipids, and a glassy sheet at twelve to sixteen percent moisture passing its glass transition in 180 to 200 degree oil so bound water flashes to steam and inflates bubbles before the foam sets rigid?",
        "expected_slugs": ["concept-arabino-galactan-protein-gelation-alkaline-saponification-and-thermal-puffing-mechanics"]
    },
    {
        "id": "KLD-06",
        "title": "Kallidaikurichi Traditional Appalam Makers' Household Collectives, Bundle Traders & Porunai Culinary Mandis",
        "query": "How was the appalam trade of the Porunai villages organized: agraharam households where a senior periya ammal keeps the secret karam proportion while daughters roll and count, neighbourhood women pooling pounding labour and verandah drying space as street standard-keepers, master-makers taking wedding and temple feast orders recommended by samayalkarar cooks, and appala vanikar agents who advance urad and karam on credit, grade and collect counted bundles for the Ambasamudram santhai and the Tirunelveli Junction, Madurai and Thiruvananthapuram provision mandis, later joined by self-help groups and cooperatives?",
        "expected_slugs": ["institution-kallidaikurichi-traditional-appalam-makers-guilds-and-porunai-culinary-mandis"]
    },
    {
        "id": "KLD-07",
        "title": "Classical Tamil Corpus and Sangam Verses on Uzhunthu, Pulse Porridges and Cakes, and Porunai River Foodways",
        "query": "Which classical Tamil texts bear on black gram and pulse cookery: Kurunthokai 68 and Natrinai, Ainkurunuru and Akananuru lines listing uzhunthu with millets, kollu and avarai, ural and ulakkai pounding to vallai work songs, Porunararruppadai and Sirupanarruppadai feasts of fried meat and cakes, medieval kali porridge, adai and urad vadai vocabulary, Siddha Pathartha Guna Chintamani on uzhunthu as a heavy strengthening food, and poetic praise of the Porunai and Pothigai as fertile Pandya country?",
        "expected_slugs": ["text-classical-tamil-corpus-and-sangam-verses-on-ulundham-kali-and-porunai-foodways"]
    },
    {
        "id": "KLD-08",
        "title": "Kallidaikurichi: Ancient Porunai Riverside Black Gram Appalam Haven of Ambasamudram Taluk",
        "query": "Which riverside town at lat 8.6900 lng 77.4600 on the south bank of the Tamirabarani in Ambasamudram taluk, Tirunelveli district, below the Pothigai hills, with agraharam streets, padithurai bathing ghats and thinnai verandahs spread with drying discs, is famous across South India as the home of the hand-pounded, shade-dried black gram appalam sent by the Tirunelveli-Shencottah railway to Travancore?",
        "expected_slugs": ["place-kallidaikurichi-ancient-porunai-appalam-haven"]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Kallidaikurichi Black Gram (Ulundu) Appalam Dough Kneading, Stone-Rolling & Sun-Drying Craft")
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
