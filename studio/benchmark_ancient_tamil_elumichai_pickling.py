#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Elumichai Pickling, Sun-Fermentation & Salt-Curing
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
        "id": "ELM-01",
        "title": "Thin-Skinned Acid Lime Selection, Cross-Quartering & Rock-Salt Rubbed Jaadi Packing",
        "query": "How do Tamil picklers select thin-skinned juicy round acid limes (Citrus aurantiifolia, elumichai), wipe them dry without washing, cut each fruit in a cross three-quarters deep while retaining the basal stem connection, rub coarse unrefined rock salt (kal uppu) into the exposed pulp and albedo, pack the fruit tightly in layers into salt-seasoned ceramic stoneware uppu jaadi crocks, and tie cloth over the mouth so anaerobic osmosis draws out a self-generated citric brine?",
        "expected_slugs": [
            "technology-acid-lime-cross-incising-rock-salt-rubbing-and-ceramic-jar-packing"
        ]
    },
    {
        "id": "ELM-02",
        "title": "Daily Sun-Basking of Salted Lime Jars, Leathery Vathal Drying & Nallennai Tempering",
        "query": "Which finishing technique sun-basks the salted lime jars on terraces for twenty to forty days while tossing the fruit daily with a dry wooden ladle so the exuded acidic brine circulates, sun-dries salted wedges on trays into black-brown leathery preserved vathal, and heats wood-pressed gingelly sesame oil (nallennai) with roasted mustard, fenugreek venthayam, asafoetida perungayam and red chilli powder to pour as a cooled floating oil cap over the cured fruit?",
        "expected_slugs": [
            "technology-aerobic-solar-vathal-curing-and-spiced-gingelly-oil-tempering"
        ]
    },
    {
        "id": "ELM-03",
        "title": "Lead-Free Glazed Stoneware Jaadi, Marakkarandi Wooden Ladles & Teak Drying Platters",
        "query": "What pickling vessels and tools comprise the Tamil household kit: wide-bellied narrow-necked lead-free high-fire glazed stoneware jars (jaadi, bharani) whose vitrified salt glaze resists citric acid corrosion and leaches no metal, cloth and areca-sheath covers tied with twine, long-handled wooden marakkarandi ladles that keep iron and moisture out of the cure, and broad teak and palmyra sun-drying platters for solar evaporation?",
        "expected_slugs": [
            "artifact-glazed-stoneware-uppu-jaadi-crocks-and-sun-basking-wooden-trays"
        ]
    },
    {
        "id": "ELM-04",
        "title": "Translucent Amber Pickled Lime Quarters in Citric Brine & Shrivelled Salt-Crusted Vathal",
        "query": "Which finished preserved products are the soft translucent amber-yellow pickled lime quarters still joined at the stem with tender albedo suspended in thick savoury citric brine glossy with chilli and gingelly oil, alongside shrivelled black-brown salt-crusted lime vathal of intense tart astringency that keeps for years in a corked jar without refrigeration and is revived in hot oil or crumbled over curd rice?",
        "expected_slugs": [
            "artifact-glossy-amber-salt-cured-elumichai-pickles-and-dry-salted-lime-vathal"
        ]
    },
    {
        "id": "ELM-05",
        "title": "pH Below 2.5 Albedo Protopectin Hydrolysis & Hypertonic Plasmolysis Above 15% NaCl",
        "query": "What food biochemistry explains lime pickle keeping without refrigeration: six to eight percent citric acid driving the brine below pH 2.5 and acid-hydrolysing the protopectin of the tough white albedo cell walls into soluble pectins for a tender translucent texture, while above fifteen percent sodium chloride creates an extreme hypertonic low water activity field that plasmolyses, dehydrates and lyses bacterial, yeast and fungal spoilage cells as a combined hurdle?",
        "expected_slugs": [
            "concept-citric-acid-pectin-hydrolysis-and-microbial-osmotic-plasmolysis"
        ]
    },
    {
        "id": "ELM-06",
        "title": "Karisal-Red Laterite Ecotone, Shencottah Gap Winds & Puliyangudi Lemon City Terroir",
        "query": "Why does the acid lime belt around Sankarankovil and Puliyangudi, the 'Lemon City' of Tenkasi and Tirunelveli districts, yield thin-skinned heavy fruit with dense aromatic peel oil glands, high juice recovery and strong citric acid titre: a transitional ecotone of black cotton karisal soil meeting gravelly red laterite loam, well-drained calcium-rich root zones, bright semi-arid sunshine and dry desiccating western winds through the Shencottah gap?",
        "expected_slugs": [
            "concept-sankarankovil-black-red-soil-ecotone-and-acid-citrus-orchard-terroir"
        ]
    },
    {
        "id": "ELM-07",
        "title": "Oorkkai as Appetiser and Palate-Cleanser, Morning Sickness & Kapha-Pitta Balance",
        "query": "What is the cultural gastronomy and Siddha therapeutics of oorkkai, the Tamil word meaning fruit steeped in salt brine: the salted lime quarter served at the top edge of the banana-leaf feast to trigger salivary and gastric secretion and cleanse the palate between rich courses, prescribed for morning sickness in pregnancy, travel and sea nausea, bilious vomiting and loss of appetite, and countering kapha phlegm while settling aggravated pitta?",
        "expected_slugs": [
            "concept-sangam-culinary-oorkkai-gastronomy-and-anti-nausea-digestive-therapeutics"
        ]
    },
    {
        "id": "ELM-08",
        "title": "Sankaranarayanar Temple Town in Tenkasi District at the Heart of the Lime Orchard Tracts",
        "query": "Which ancient Pandya-country temple town in Tenkasi district at lat 9.1667 lng 77.5333, built around the Sankaranarayanar Temple that joins Shiva and Vishnu in a single icon and holds the Aadi Thapasu festival, sits in semi-arid mullai scrub and karisal plain below the Western Ghats and is ringed with the most productive acid-lime orchard tracts in Tamil Nadu beside Puliyangudi?",
        "expected_slugs": [
            "place-sankarankovil-ancient-pandya-elumichai-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Elumichai Pickling, Sun-Fermentation & Salt-Curing")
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
