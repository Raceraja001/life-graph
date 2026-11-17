#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Palm Leaf Umbrella Panai Kudai & Basketry Craft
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
        "id": "PKD-01",
        "title": "Lidded Herb Vapour Vat, Seven-Day Dew-and-Sun Sand Bleaching & Pattai Cheevu Strip Gauge",
        "query": "How are tender palmyra spear leaflets prepared at Manapad by standing the unopened ivory crown frond in a lidded earthen steaming vat over a simmering neem, tulsi and veppalai bark decoction so medicated vapour relaxes the folded lamina against silverfish and borer beetle, pegging the opened leaflets on white quartz sand through a seven-day alternating dew-and-sun bleaching cycle until the strip turns bone-ivory, and drawing each leaflet through the calibrated multi-blade pattai cheevu slicing comb into finger-width viral strip grades?",
        "expected_slugs": [
            "technology-tender-palmyra-leaflet-steaming-sun-bleaching-and-strip-slicing"
        ]
    },
    {
        "id": "PKD-02",
        "title": "Naduvu Valayam Apex Hub Collar, Sixty-Degree Rib Cage & Reversed-Grain Double Lining",
        "query": "Which fabrication method builds the rigid conical panai kudai as a framed shell by socketing sixteen to twenty-four split bamboo ribs into a turned wooden apex hub collar called naduvu valayam, splaying them to a fixed sixty-degree apex half-angle with their tips sprung into a steam-bent bamboo tension hoop, then double-lining the roof with two opposed layers of bleached leaflet laid in reversed grain and shingled so every midrib overlaps the seam beneath it, stitched down with palmyra naar in a running spiral twill plait under a wax-and-lime luted crown button?",
        "expected_slugs": [
            "technology-conical-panai-kudai-umbrella-ribbing-and-plaiting-architecture"
        ]
    },
    {
        "id": "PKD-03",
        "title": "Hand Kudai by Span, Four-Span Idaiyar Urai Shepherd Back-Canopy & Thalai Kudai Head-Cradle Hat",
        "query": "What graded rain gear of the Tamil countryside runs from a one to two span hand-held leaf umbrella on a stub bamboo haft, to the great four-span idaiyar urai kudai shepherd back-canopy slung over the shoulders and lashed with a naar breast cord so it roofs the herdsman and the lamb carried under it while leaving both hands free for crook and sling, to the thalai kudai field rain-hat, a shallow unribbed cone on a woven cane head-cradle letting a transplanting farmer stoop all day in drizzle, each re-skinned over the same rib cage?",
        "expected_slugs": [
            "artifact-traditional-conical-panai-kudai-umbrellas-and-waterproof-field-hats"
        ]
    },
    {
        "id": "PKD-04",
        "title": "Twelve-Strip Checker Gift Kottan, Vetrilai Pettagam Betel Sleeve & Ash-Lined Marakkal Grain Petti",
        "query": "Which plaited vessel range of the Manapad coastal weavers includes the small double-walled gift kottan worked at twelve hair-fine strips to the inch so tight it holds dry salt without leaking, the flat hinged vetrilai pettagam betel pouch that keeps betel leaf, areca and lime moist in a fisherman's waistband at sea, and the shoulder-high palmyra leaf grain storage petti of three to ten marakkal capacity whose double skin is interlined with wood ash and dried neem leaf and whose rim is lime-luted against salt-laden coastal air?",
        "expected_slugs": [
            "artifact-tightly-plaited-palm-leaf-kottan-baskets-and-grain-storage-petti"
        ]
    },
    {
        "id": "PKD-05",
        "title": "Critical Sliding Angle Sheet Flow, 105-Degree Wax Contact Angle & Suppressed Leeward Vortex Shedding",
        "query": "Why does a sixty-degree apex half-angle leaf cone outperform a flat shield, keeping every point of the roof steeper than the critical sliding angle of a water film so droplets never pool but join a thin radial sheet flow accelerating down the midrib grooves to the rim drip line, while Borassus epicuticular wax platelets holding a static contact angle near one hundred and five degrees make drops bead and roll instead of wicking through the plait, and the sloping shell deflects the pressure resultant so the leeward vortex shedding that flips a flat parasol is suppressed?",
        "expected_slugs": [
            "concept-conical-geometry-rain-shedding-hydrodynamics-and-wind-deflection"
        ]
    },
    {
        "id": "PKD-06",
        "title": "Calcareous Sandstone Heat, Reflected Sand Glare, Low-Humidity Salt Breeze & Hundred Stems a Hectare",
        "query": "Why does the Manapad headland cure leaf better than inland yards, where the calcareous red sandstone bluff and teri dune apron radiate stored heat upward while pale quartz sand reflects glare onto the underside of spread leaflets so both faces bleach at once, a steady salt-laden onshore south-west breeze holds afternoon relative humidity low and dries leaf by convection without mildew blooms, and a shallow calcareous water table carries a dense self-seeded palmyrah canopy of well over a hundred mature Borassus stems to the hectare within a bullock-cart hour of each cottage?",
        "expected_slugs": [
            "concept-manapad-marine-littoral-sun-drying-and-palmyra-canopy-ecology"
        ]
    },
    {
        "id": "PKD-07",
        "title": "Mullai Aayar Personal Kit, Nose-Down Windbreak Over the Pen Fire & Marutham Transplanting-Season Kudai",
        "query": "What customs governed the leaf umbrella among Mullai aayar and idaiyar herding folk who cut and re-skinned their own kudai before the kar rains, slung it on the crook when dry, pitched it nose-down as a windbreak over the night fire at the cattle pen and lent it to a stranger on the grazing track as an unrefusable courtesy, and among Marutham uzhavar paddy farmers who plaited a new one each transplanting season, stacked it in the threshing shed eaves, carried it on the plough shoulder at dawn and held it over the seed basket at sowing?",
        "expected_slugs": [
            "concept-sangam-shepherds-and-farmers-panai-kudai-weatherproofing-customs"
        ]
    },
    {
        "id": "PKD-08",
        "title": "Manapad at lat 8.3800 lng 78.0700: Bleaching-Yard Sand Flats, Groves Behind the Bluff and Kudai Cottages",
        "query": "Which neithal headland village on a calcareous red sandstone bluff in the Gulf of Mannar at lat 8.3800 lng 78.0700, about eighteen kilometres south of Tiruchendur in Thoothukudi district, is the hereditary seat of palmyra leaf craft, its bare white quartz sand flats serving as open-air bleaching yards for pegged-out spear leaflets, its dense self-seeded palmyrah groves on the calcareous shelf behind the bluff supplying frond year round, and its verandah cottages making conical panai kudai umbrellas and fine checkered kottan baskets?",
        "expected_slugs": [
            "place-manapad-ancient-neithal-palm-basketry-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Palm Leaf Umbrella Panai Kudai & Basketry Craft")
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
