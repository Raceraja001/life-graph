#!/usr/bin/env python3
"""
Benchmark: Batch 69 Corpus 1 - Ancient Tamil Palm Toddy Tapping, Fermentation & Spathe Husbandry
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
        "id": "TOD-01",
        "title": "Thallu Ankle Loop, Thadukattai Spathe Bruising, Paalai Kathi Slicing & Chunam-Lined Pathani Pot",
        "query": "How does a palmyra climber ascend the 20 to 30 metre Borassus trunk with a thallu foot-loop, bruise the young paalai spathe for days with a wooden thadukattai bone-crusher to start phloem sap flow, shave the spathe tip morning and evening with a paalai kathi, and hang an earthen pot smeared inside with slaked shell chunam lime to keep sweet pathani or left unlimed for toddy?",
        "expected_slugs": [
            "technology-palmyra-spathe-bruising-earthen-pot-hanging-and-lime-slaking"
        ]
    },
    {
        "id": "TOD-02",
        "title": "Starter-Free Epiphytic Yeast Toddy in Sun-Warmed Pots & Earthenware Retort Arakku Distillation",
        "query": "Without any added starter, how do epiphytic wild Saccharomyces cerevisiae yeasts on the spathe, pot walls and knife turn sucrose-rich palmyra sap in unlined terracotta pots warmed by the tropical sun into frothy 4 to 6 percent ABV kallu within hours, and how was toddy boiled in earthenware retort stills with vapour condensed in a cooled pot into high-proof arakku arrack?",
        "expected_slugs": [
            "technology-wild-yeast-toddy-fermentation-and-distillation-dynamics"
        ]
    },
    {
        "id": "TOD-03",
        "title": "Ox-Hide Kaal-Vilangu, Leather Chest Guard, Crescent Knife Scabbard & Kudam Kalayam Pots",
        "query": "What is in the palmyra climber's kit: cured ox-hide or twisted palmyra-fibre kaal-vilangu ankle thongs, a thick leather chest guard against the rough trunk, a hardwood spathe mallet, a curved crescent knife in a wooden scabbard at the waist, and porous round terracotta kudam kalayam pots lowered on a rope?",
        "expected_slugs": [
            "artifact-palmyra-leather-climbing-straps-bone-mallets-and-toddy-pots"
        ]
    },
    {
        "id": "TOD-04",
        "title": "Milky-White Fizzing Kallu in Kottan Thonnai Leaf Cups vs Calcium-Stabilized B-Vitamin Pathani",
        "query": "At dawn, which two palmyra drinks are lowered: milky-white effervescent sweet-tart yeasty fresh toddy drunk at the tree foot from folded palmyra leaf cups called kottan or thonnai before the sun sours it, and cooling unfermented calcium hydroxide stabilized pathani rich in potassium, iron and B-complex vitamins?",
        "expected_slugs": [
            "artifact-effervescent-fresh-kallu-toddy-and-calcium-stabilized-pathani"
        ]
    },
    {
        "id": "TOD-05",
        "title": "Biphasic Yeast-to-Acetobacter Relay: Ethanol Oxidized via Acetaldehyde to Palm Vinegar",
        "query": "Explain the biphasic two-phase microbial relay in unpasteurized palm sap: budding Saccharomyces and fission Schizosaccharomyces yeasts first ferment sucrose to ethanol and CO2, then aerobic Acetobacter and Gluconobacter oxidize the ethanol through acetaldehyde to acetic acid, so day-old toddy becomes sour toddy and finally palm vinegar used for pickling.",
        "expected_slugs": [
            "concept-heterofermentative-ethanol-acetic-acid-microbiology-in-toddy"
        ]
    },
    {
        "id": "TOD-06",
        "title": "Western Ghats Rainshadow Littoral, Deep Sand over Saline Aquifers & High-Brix Drought Sap",
        "query": "Why do palmyras on the rainshadow coastal plains of Sayalgudi, Thoothukudi and Ramanathapuram, in the lee of the Western Ghats and missing the southwest monsoon, keep yielding dense mineral-rich high sugar Brix sap in severe drought, with massive taproots reaching saline aquifers under deep sandy soils?",
        "expected_slugs": [
            "concept-ramanathapuram-arid-littoral-palmyra-belt-and-groundwater-terroir"
        ]
    },
    {
        "id": "TOD-07",
        "title": "Chief Pouring Brimming Cups of Theeral for Panar Before Karanthai Cattle-Recovery Raids",
        "query": "In Sangam society, how did a king pour brimming cups of clear scented theeral and naravu wine with his own hand for panar bards and warriors before the karanthai expedition to recover raided cattle and at the victory feast afterwards, as the highest mark of royal affection and munificence?",
        "expected_slugs": [
            "concept-sangam-toddy-drinking-rituals-heroic-feasting-and-warrior-hospitality"
        ]
    },
    {
        "id": "TOD-08",
        "title": "Sayalgudi at lat 9.1833 lng 78.4333: Millions of Palmyras & Panang Kalkandu Palm Candy",
        "query": "Which coastal desert palai town of Ramanathapuram district at lat 9.1833 lng 78.4333 on the Gulf of Mannar in old Pandya country is famed for millions of ancient palmyra trees and the making of unrefined panang kalkandu palm candy?",
        "expected_slugs": [
            "place-sayalgudi-ancient-pandya-palmyra-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 69 - Ancient Tamil Palm Toddy Tapping, Fermentation & Spathe Husbandry")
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
