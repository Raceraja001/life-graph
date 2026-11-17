#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Gooseberry Nellikai Honey-Soaking & Preserve Confectionery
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
        "id": "NLK-01",
        "title": "Wild Amla Micro-Needle Perforation, Rock-Salt Brine Tannin Leaching & Forest Honey Slow-Infusion",
        "query": "How do the Athoor foothill households cure wild gooseberries (Phyllanthus emblica, kaattu nellikai) in honey: picking small hard six-ribbed wild fruit, pricking every fruit all over with fine bone and bamboo micro-needles until hundreds of capillary channels reach the stone, steeping the perforated fruit three to seven days in coarse rock-salt brine with turmeric to leach out hydrolysable tannins and puckering astringency, steam-wilting it on bamboo trays, and then immersing it wholly in raw unheated Sirumalai cliff forest honey in a cloth-tied crock for forty to forty-eight days until the saturated fruit sinks and turns translucent as thein nellikai?",
        "expected_slugs": [
            "technology-wild-amla-perforation-brining-tannin-leaching-and-honey-infusion"
        ]
    },
    {
        "id": "NLK-02",
        "title": "Step-Wise Jaggery Syrup Candying, Aerobic Solar Murabba Glazing & Mud-Luted Matka Aging",
        "query": "Which finishing technique candies the tannin-leached gooseberry by raising palm jaggery and cane jaggery syrup step by step through half-string, one-string and two-string consistency (oru kambi pagu) over three to seven days so sucrose replaces cell water without shrivelling the fruit, basks the open bronze uruli pans in direct morning sun to take a hard glossy murabba glaze while covering them at night against dew, finishes with cardamom, dry ginger, pepper and saffron, and then seals fruit and heavy syrup in a mud-luted earthen matka buried in paddy husk or ash for months of anaerobic aging while sucrose inverts into dark nellikai lehyam?",
        "expected_slugs": [
            "technology-solar-nellikai-murabba-candying-and-earthen-pot-syrup-aging"
        ]
    },
    {
        "id": "NLK-03",
        "title": "Translucent Sunken Thein Nellikai, Glossy Murabba Mittai, Infusion Honey Syrup & Aged Lehyam",
        "query": "Which finished preserved products are the whole translucent amber honey-impregnated gooseberries that have sunk to the bottom of the crock with their six ribs still sharp and every needle track filled with honey, eaten one at dawn on an empty stomach as a longevity rasayana, together with the hard-glossy jaggery murabba and sugar-crusted nellikai mittai sold at temple fairs, the thinned sharply aromatic infusion honey decanted as a tonic syrup for cough and sore throat, and the thick almost black spiced lehyam aged in earthen pots and taken by the spoon, all keeping for years in a corked jar without refrigeration?",
        "expected_slugs": [
            "artifact-glazed-honey-soaked-translucent-nellikai-confections-and-syrups"
        ]
    },
    {
        "id": "NLK-04",
        "title": "Bone & Bamboo Needle Pricking Boards, Palmyra Drying Trays, Porous Unglazed Crocks & Bronze Uruli",
        "query": "What vessels and implements make up the Tamil gooseberry preserve toolkit: sharpened deer and goat bone needles and split bamboo splinters set in wooden handles or driven in close rows into a hardwood pricking board so a fruit rolled under the palm takes two hundred holes, open-woven palmyra-rib and bamboo-splint drying trays and teak platters, porous low-fired unglazed terracotta crocks and narrow-necked matka pots whose breathing clay wall evaporates a film of moisture to keep the honey cool, cloth and areca-sheath covers tied with twine and clay luting, flat river stone weights that hold floating fruit under, dry wooden marakkarandi ladles, and the heavy cast bronze uruli for syrup, with iron awls refused because tannin strikes an inky blue-black stain?",
        "expected_slugs": [
            "artifact-micro-perforating-bone-needles-and-porous-clay-infusion-crocks"
        ]
    },
    {
        "id": "NLK-05",
        "title": "Emblicanin Polyphenol Chelation of Ascorbate & Water Activity 0.85 Hypertonic Honey Diffusion",
        "query": "What food biochemistry explains the gooseberry preserve: six hundred to seven hundred milligrams of ascorbic acid per hundred grams whose hydrolysable tannin polyphenols, emblicanin A and B, punigluconin, pedunculagin and gallic acid, chelate copper and iron ions and shield the ascorbate from metal-catalysed and enzymic oxidation so the vitamin shows unusual thermostability through blanching and jaggery boiling, while raw honey at eighty percent dissolved glucose and fructose with water activity near zero point six forms an extreme hypertonic field whose osmotic pressure gradient draws cell water out and carries sugars inward by counter-current Fickian diffusion until the fruit loses buoyancy, dropping water activity below the zero point eight five threshold for bacteria, yeasts and moulds?",
        "expected_slugs": [
            "concept-ascorbic-acid-thermostability-and-osmotic-hypertonic-sugar-diffusion"
        ]
    },
    {
        "id": "NLK-06",
        "title": "Charnockite Gravelly Red Loam of the Kamarajar Sagar Valley & Wild versus Grafted Amla Terroir",
        "query": "Why does the Athoor valley above the Kamarajar Sagar and Manjalar reservoirs yield gooseberries that take honey well: shallow free-draining gravelly red loam and sandy clay regolith weathered from charnockite and hornblende gneiss on the Sirumalai foothill slopes, poor in nitrogen, stressing wild Phyllanthus emblica into small hard dense thick-fleshed fruit of high tannin and very high ascorbic acid titre unlike the large watery grafted Banarasi, Krishna and Chakaiya plains cultivars that disintegrate in honey, set in a Kurinji-Mullai ecotone of bright semi-arid days and cool hill nights whose iluppai, kurinji and tamarind bloom gives the Apis dorsata cliff combs a dark resinous slow-crystallising multifloral honey?",
        "expected_slugs": [
            "concept-athoor-kamarajar-valley-red-loam-and-wild-sirumalai-nellikai-terroir"
        ]
    },
    {
        "id": "NLK-07",
        "title": "Saakaa Moovaa Nellikkani of Athiyaman and Avvaiyar, Triphala Rasayana & Kayakalpa Rejuvenation",
        "query": "What is the cultural and pharmacological meaning of the gooseberry in Tamil tradition: the chieftain Athiyaman Neduman Anji of Thagadur guarding a rare hill tree whose single fruit was said to confer deathlessness and silently giving that saakaa moovaa nellikkani to the aged poet Avvaiyar rather than eating it himself, making the fruit the emblem of selfless patronage and long life; and the Siddha reading behind the symbol in which nellikai is the chief kayakalpa rasayana drug, the sour-astringent member of Triphala with kadukkai and thandrikkai, base of amla lehyam and chyavana preparations, tridosha-balancing and pitta-cooling, prescribed for premature greying, failing eyesight, weak digestion, bleeding gums and loss of vigour?",
        "expected_slugs": [
            "concept-sangam-royal-avvaiyar-athiyaman-longevity-amla-and-siddha-kayakalpa"
        ]
    },
    {
        "id": "NLK-08",
        "title": "Old Taluk Town Below the Sirumalai Range in Dindigul District at the Reservoir Valley Edge",
        "query": "Which old taluk town and village cluster in Dindigul district at lat 10.2900 lng 77.8500, set in Kurinji-Mullai foothill country where the Sirumalai range falls to the Kamarajar Sagar and Manjalar reservoir valley on the roads from Dindigul to Natham and Palani below the Nayak fort rock, served historically as a transit point for hill produce and holds in its courtyards the unglazed terracotta infusion crocks, needle boards and solar drying trays of the honey-soaked nellikai and murabba preserve craft?",
        "expected_slugs": [
            "place-athoor-ancient-dindigul-nellikai-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Gooseberry Nellikai Honey-Soaking & Preserve Confectionery")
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
