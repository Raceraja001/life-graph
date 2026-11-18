#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Sirkazhi Lower Kollidam Riverine Split Bamboo Basketry,
Fish Traps (Pari) & Grain Storage (Nel Kuthir)
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "SRK-01",
        "title": "Riverbank Culm Curing, Longitudinal Knife Splitting & Flexible Reed Paring",
        "query": "How do Sirkazhi bamboo weavers on the lower Kollidam prepare culms: felling two-to-four-year-old mul moongil Bambusa bambos and kal moongil Dendrocalamus strictus in the dry months and waning moon, sinking them for weeks in a Kollidam side channel or tank (oora vaithal) to leach starch, then cleaving them end to end with a curved knife into halves, quarters and skin, middle and pith layers and paring them through a gauge into paper-thin translucent splints?",
        "expected_slugs": ["technology-riverbank-culm-curing-longitudinal-splitting-and-flexible-reed-paring"],
    },
    {
        "id": "SRK-02",
        "title": "Funnel-Throat Wicker Fish Trap Weaving & Paddy Kuthir Granary Plaiting",
        "query": "What is the weaving procedure for a Sirkazhi non-return funnel fish trap with an odd number of stakes, kal moongil hoops, open-twined walls and an inward cone of needle-pointed splints that springs shut behind the fish, and for plaiting a tall nel kuthir granary in tight twill on a raised plinth with a stoppered draw hole and a cow dung and red earth daub renewed before the Thai harvest?",
        "expected_slugs": ["technology-funnel-throat-wicker-fish-trap-weaving-and-paddy-kuthir-granary-plaiting"],
    },
    {
        "id": "SRK-03",
        "title": "Woven Split-Bamboo Pari Fish Traps & Cylindrical Paddy Kuthirs",
        "query": "What do the finished pari fish traps and nel kuthirs of the Sirkazhi delta look like: a one-to-two-metre tapering split-bamboo trap with a 25 to 50 cm mouth set mouth upstream in gaps of mud barriers across drained samba field outlets to catch murrel, keluthi and kendai, oottha plunge baskets and creels, and a 1.2 to 2.5 metre dung-coated granary holding seed paddy with neem leaves?",
        "expected_slugs": ["artifact-woven-split-bamboo-pari-fish-traps-and-cylindrical-paddy-kuthirs"],
    },
    {
        "id": "SRK-04",
        "title": "Curved Iron Bamboo-Splitting Knives & Hardwood Strip Gauges",
        "query": "Which tools does a Sirkazhi Medhar bamboo weaver use: the hooked koduval billhook, the thick-backed curved iron splitting knife acting as a rolling fulcrum in the cleft, the small seevu kathi paring knife, hardwood alavu palagai strip gauges of tamarind, vaagai or iluppai with paired blades and slots for width and thickness, nail-board gauges, kottapuli mallet and oosi awl forged by the village kollan?",
        "expected_slugs": ["artifact-curved-iron-bamboo-splitting-knives-and-hardwood-strip-gauges"],
    },
    {
        "id": "SRK-05",
        "title": "Bamboo Vascular-Bundle Anatomy, Flexural Rigidity & Silica Durability",
        "query": "Why does split bamboo cleave straight and bend when pared thin: parallel vascular bundles with sclerenchyma fibre caps and no radial rays, a graded wall with 50-60 percent fibre at the skin versus 15-25 percent at the pith, flexural rigidity EI = E b t^3/12 and bending strain t/2R so that thin splints act as springy cantilevers in a fish trap throat, epidermal silica phytoliths, and starch leaching against Dinoderus borers?",
        "expected_slugs": ["concept-bamboo-vascular-bundle-flexural-rigidity-and-silica-rich-culm-durability"],
    },
    {
        "id": "SRK-06",
        "title": "Sangam Porunararruppadai & Sirupanarruppadai on Riverine Fishing, Paddy Plenty and Baskets",
        "query": "What do the Pathupattu idylls say about the Chola delta: Mudathama Kanniyar's Porunararruppadai on Karikal Valavan and the never-failing Kaveri, Nallur Nathathanar's Sirupanarruppadai on Nalliyakodan of Oymanadu passing Neithal fishing towns and Marutham farm towns, and Kadiyalur Uruthirangannanar's Pattinappalai on Puhar fisherfolk and warehouses, given that the arruppadai poems describe landscapes rather than trap-weaving technique?",
        "expected_slugs": ["text-sangam-porunararruppadai-and-sirupanarruppadai-on-riverine-fish-traps-and-baskets"],
    },
    {
        "id": "SRK-07",
        "title": "Sirkazhi Traditional Medhar Basket-Weaver Communities & Delta Grain Mandis",
        "query": "How are the Medhar (Medara) bamboo-weaving households of Sirkazhi organised, with men splitting and women paring, plaiting and selling, street clusters sharing soaking places under a headman, harvest paddy payments from landlords and temples, sales at weekly santhais and Vaitheeswaran Koil festivals, and the delta paddy trade of commission agents, rice mills, regulated markets and Direct Purchase Centres?",
        "expected_slugs": ["institution-sirkazhi-traditional-medhar-basket-weavers-guilds-and-delta-grain-mandis"],
    },
    {
        "id": "SRK-08",
        "title": "Sirkazhi: Ancient Cholanadu Bamboo Haven (Venupuram)",
        "query": "Which temple town at lat 11.2300 lng 79.7300 in Mayiladuthurai district, south of the lower Kollidam and 20 km from Poompuhar, birthplace of Thirugnana Sambandar with the Sattainathar Brahmapureeswarar temple, is known by the Tevaram name Venupuram, the bamboo city, and still has Medhar weavers making pari traps and kuthir granaries?",
        "expected_slugs": ["place-sirkazhi-ancient-cholanadu-bamboo-haven"],
    },
]


def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]


def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Sirkazhi Lower Kollidam Split Bamboo Basketry, Pari Fish Traps & Nel Kuthir")
    print(f"Model: {MODEL_NAME} | Dimension: 1024 | Total Queries: {len(BENCHMARK_QUERIES)}")
    print("=" * 80)

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    passed = 0
    total = len(BENCHMARK_QUERIES)

    for item in BENCHMARK_QUERIES:
        qid = item["id"]
        expected = item["expected_slugs"]

        q_emb = get_embedding(item["query"])
        cur.execute("""
            SELECT node_slug, 1 - (embedding <=> %s::vector) AS sim
            FROM rag_chunks
            ORDER BY embedding <=> %s::vector
            LIMIT 5;
        """, (q_emb, q_emb))
        rows = cur.fetchall()

        top_match = rows[0][0] if rows else "NONE"
        top_sim = rows[0][1] if rows else 0.0

        matched = False
        for rank, (r_slug, _) in enumerate(rows):
            if r_slug in expected:
                matched = True
                status = "PASS" if rank == 0 else f"RANK-{rank+1}"
                print(f"[{qid}] {status} | Top: {top_match} ({top_sim:.4f}) | Expected: {expected}")
                if rank == 0:
                    passed += 1
                break
        if not matched:
            print(f"[{qid}] FAIL | Top: {top_match} ({top_sim:.4f}) | Expected: {expected}")

    cur.close()
    conn.close()

    print("=" * 80)
    acc = (passed / total) * 100
    print(f"Results: {passed}/{total} passed Top-1 ({acc:.1f}%)")
    print("=" * 80)
    if acc < 100.0:
        sys.exit(1)


if __name__ == "__main__":
    main()
