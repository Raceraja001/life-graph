#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Vilathikulam Black Cotton Soil Round Chilli (Gundu Milagai)
Sun-Drying, Oleoresin Maturation & Podi Grinding.

8 retrieval probes (VLT-01 .. VLT-08) against rag_chunks; requires 8/8 Top-1.
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "VLT-01",
        "title": "Technology: Rainfed Karisal Sowing & Pericarp-Maturity Picking",
        "query": "How do Vilathikulam black-soil farmers grow round gundu milagai chilli as a rainfed maanaavaari crop on north-east monsoon moisture alone, with Purattasi nursery sowing of saved seed, Aippasi transplanting, dust-mulch hoeing, and repeated dawn hand-picking of only fully red pazhutha sivappu pods with the stalk on?",
        "expected_slugs": ["technology-karisal-rainfed-sowing-and-selective-pericarp-maturity-hand-picking"],
    },
    {
        "id": "VLT-02",
        "title": "Technology: Terrace Solar Curing & Kallural Podi Pounding",
        "query": "What is the procedure for sun-drying fresh round chilli on palm-leaf mats on terraces and threshing yards for ten to fifteen days, turning the pods, covering them at night against dew and avoiding white vellai sun-scald, and then roasting the vathal with urad dal and sesame and pounding it into milagai podi in a stone kallural with an ulakkai pestle?",
        "expected_slugs": ["technology-terrace-solar-dehydration-and-mortar-pestle-milagai-podi-pulverization"],
    },
    {
        "id": "VLT-03",
        "title": "Artifact: Cured Gundu Milagai Pods & Milagai Podi",
        "query": "Describe the finished sun-cured gundu milagai vathal pod (its round shape, glossy oxblood-red colour, thick wall, rattling seeds and trade grades such as mudhal tharam and kaasu milagai) and the family of milagai podi powders such as idli gunpowder, paruppu podi and kuzhambu podi made from it.",
        "expected_slugs": ["artifact-sun-cured-deep-red-round-gundu-milagai-pods-and-spiced-milagai-podi"],
    },
    {
        "id": "VLT-04",
        "title": "Artifact: Palmyra Drying Mats & Kallural Mortars",
        "query": "How are the twill-woven palmyra leaf panai olai paai drying mats of chilli households made, why are they better than tarpaulin or bare stone for curing chilli, and what are the form and use of the floor-sunk granite kallural mortar and its iron-ringed poon wooden ulakkai pestle?",
        "expected_slugs": ["artifact-woven-palm-drying-mats-and-stone-kallural-pulverizing-mortars"],
    },
    {
        "id": "VLT-05",
        "title": "Concept: Capsaicinoid, Carotenoid & Water-Activity Chemistry",
        "query": "Why does chilli pungency from placental capsaicin concentrate during sun drying while the red capsanthin carotenoid colour fades with UV, heat and oxygen, and how do water activity and hygroscopic equilibrium moisture govern aflatoxin risk and storage of dried chilli and podi?",
        "expected_slugs": ["concept-capsaicinoid-concentration-carotenoid-pigment-stability-and-hygroscopic-balance"],
    },
    {
        "id": "VLT-06",
        "title": "Concept: Vaippar Basin Karisal Vertisol Terroir",
        "query": "What soil and climate terroir of the Vaippar river black cotton vertisol plain around Vilathikulam, with its smectite clay shrink-swell cracks, alkaline kankar subsoil, low nitrogen and semi-arid north-east monsoon rain shadow, produces small dense thick-walled deep-red Ramnad Mundu round chillies?",
        "expected_slugs": ["concept-vilathikulam-vaippar-basin-black-cotton-karisal-vertisol-terroir"],
    },
    {
        "id": "VLT-07",
        "title": "Concept: Kari/Milagu to Milagai Transition & Chilli Cart Trade",
        "query": "How did Tamil pungency shift from Sangam kari and milagu black pepper to the American chilli named milagai, the pepper-fruit, after Portuguese introduction in the sixteenth century, and how did bullock-cart convoys carry dryland chilli to Virudhunagar merchants and Thoothukudi port, reversing the old pepper trade roads?",
        "expected_slugs": ["concept-sangam-kari-and-milagu-pungency-transition-and-dryland-spice-cart-commerce"],
    },
    {
        "id": "VLT-08",
        "title": "Institution: Karisal Farmers' Collectives & Spice Mandis",
        "query": "What village institutions of exchange labour, women's chilli picking gangs and seed custody, and what market institutions of commission mandis, crop credit, finger-signal towel bargaining auctions and the magamai merchants' fund, organised the Vilathikulam and Virudhunagar dried chilli trade?",
        "expected_slugs": ["institution-vilathikulam-traditional-karisal-farmers-guilds-and-vaippar-spice-mandis"],
    },
]

# Supplementary probes for the place and text nodes (reported, not counted in the 8/8 gate).
SUPPLEMENTARY_QUERIES = [
    {
        "id": "VLT-S1",
        "title": "Place: Vilathikulam",
        "query": "Which taluk town at lat 9.15 lng 78.17 in northern Thoothukudi district on the Vaippar black-soil plain, near Ettayapuram and Kovilpatti, is a historic Pandya and poligar-country centre of round red chilli growing?",
        "expected_slugs": ["place-vilathikulam-ancient-pandya-milagai-haven"],
    },
    {
        "id": "VLT-S2",
        "title": "Text: Classical Corpus & Karisal Folklore on Pungency",
        "query": "What do Sangam texts like Akananuru 149, Siddha gunapadam verse, chilli-picking and ulakkai pounding songs, Tamil chilli proverbs and Ki. Rajanarayanan's karisal literature record about pungency and milagai?",
        "expected_slugs": ["text-classical-tamil-corpus-and-regional-folklore-on-spicy-dryland-pungency-and-milagai"],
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
    print("BENCHMARK: Ancient Tamil Vilathikulam Gundu Milagai Sun-Drying & Podi Grinding")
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
