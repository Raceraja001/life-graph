#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Authoor Betel Vine Agronomy & Areca Nut Mastication Culture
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
        "id": "VTL-01",
        "title": "Kodi Kaal Raised Beds, Living Agathi Sesbania Trellis & Hand-Trained Piper betle Vines",
        "query": "How do Authoor kodi kaal growers cut long raised beds between parallel water trenches, plant rows of living Agathi (Sesbania grandiflora) trees as trellis standards, hand-train Piper betle vine cuttings up the Agathi bark with banana-fibre ties, splash silty canal water from the trenches with pots, and pluck heart-shaped leaves by thumbnail every few weeks?",
        "expected_slugs": [
            "technology-authoor-betel-vine-trench-cultivation-and-agathi-trellising"
        ]
    },
    {
        "id": "VTL-02",
        "title": "Chank-Shell Chunam, Folded Thamboolam Quid & Alkaline Saliva Turning Brick-Red",
        "query": "What chewing technique smears a thin film of calcium hydroxide slaked lime burnt from marine chank and mollusc shells on the back of a betel leaf, folds in shaved areca nut with clove, cardamom and nutmeg, and relies on the alkaline lime raising salivary pH to free arecoline alkaloids and phenolic aromas, turning the saliva brick-red?",
        "expected_slugs": [
            "technology-traditional-chunam-vetrilai-paaku-mastication-and-salivary-chemistry"
        ]
    },
    {
        "id": "VTL-03",
        "title": "Partitioned Chellam Box, Chunambu Chimizh, Yali-Headed Paakku Vetti & Brass Padigam Spittoon",
        "query": "Which household brass betel set comprises a lidded partitioned chellam box with compartments for leaves, nut slices and cloves, a small chunambu chimizh lime pot with spatula, a hinged paakku vetti nut-cracker with dragon or yali-headed handles, and a heavy wide-mouthed brass padigam spittoon for red spittle?",
        "expected_slugs": [
            "artifact-brass-chellam-betel-boxes-nut-crackers-and-spittoons"
        ]
    },
    {
        "id": "VTL-04",
        "title": "Kodi vs Naadan Vetrilai Grading, Kavuli Banana-Fibre Bundles & Camphor-Rosewater Seeval",
        "query": "How are Authoor betel leaves graded into tender kodi vetrilai and pungent naadan vetrilai, counted in hundreds, stacked face to face into an adukku and tied in moistened banana-fibre kavuli bundles to keep them turgid, while boiled sun-dried kamugu areca is shaved into seeval slices scented with pachai karpooram edible camphor and panneer rose water?",
        "expected_slugs": [
            "artifact-bundled-authoor-vetrilai-leaves-and-scented-kamugu-areca-slices"
        ]
    },
    {
        "id": "VTL-05",
        "title": "Eugenol, Hydroxychavicol & Chavibetol Against Streptococcus mutans and Candida",
        "query": "Which phenylpropanoid phenols in betel leaf essential oil, namely eugenol, hydroxychavicol and chavibetol, disrupt bacterial membranes and biofilms of oral pathogens like Streptococcus mutans and Candida, stimulate digestive enzymes after meals, scavenge free radicals and freshen breath?",
        "expected_slugs": [
            "concept-eugenol-hydroxychavicol-phenolic-antimicrobial-biochemistry"
        ]
    },
    {
        "id": "VTL-06",
        "title": "Perennial Tamirabarani Alluvial Loam, Riparian Humidity & 10-Day Leaf Shelf Life",
        "query": "Why does Authoor betel leaf taste spicy-pungent, have a thick fleshy petiole and stay fresh for up to 10 days after plucking: the perennial sweet-water Tamirabarani fed by both monsoons, deep alluvial loam with high soil organic matter, a humid shaded riparian microclimate and mineral-laden irrigation water?",
        "expected_slugs": [
            "concept-tamirabarani-alluvium-terroir-and-microclimatic-leaf-pungency"
        ]
    },
    {
        "id": "VTL-07",
        "title": "Virundhombal Welcome, Nitchayathartham Tray Exchange & Betel-Turmeric-Coconut Farewell",
        "query": "What Tamil social custom welcomes guests with betel leaves and areca nut as virundhombal, seals marriage alliances by exchanging thamboolam trays at the nitchayathartham betrothal, sends married women off with betel, turmeric and coconut, and saw kings honour poets and envoys with betel?",
        "expected_slugs": [
            "concept-sangam-thamboolam-hospitality-and-auspicious-ritual-culture"
        ]
    },
    {
        "id": "VTL-08",
        "title": "Authoor Village on the Southern Tamirabarani Bank Between Srivaikuntam and Tiruchendur",
        "query": "Which riparian village on the southern bank of the Tamirabarani in Thoothukudi district at lat 8.6083 lng 78.0750, between Srivaikuntam and Tiruchendur near Punnaikayal, is famed as the world capital of betel cultivation amid paddy, banana and coconut marutham agro-ecosystems?",
        "expected_slugs": [
            "place-authoor-ancient-tamirabarani-vetrilai-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Authoor Betel Vine Agronomy & Areca Nut Mastication Culture")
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
