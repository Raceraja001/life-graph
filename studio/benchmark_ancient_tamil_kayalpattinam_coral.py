#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Kayalpattinam Sea-Coral (Pavazham) Reef Gathering, Bead Grinding,
Perforation & Maritime Guild Commerce.

8 retrieval probes (KYP-01 .. KYP-08) against rag_chunks; requires 8/8 Top-1.
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "KYP-01",
        "title": "Technology: Shallow-Reef Coral Dredging & Rotary-Wheel Abrading",
        "query": "How did Kayalpattinam workers wade, dive and drag-dredge the shallow pavazha-paarai reefs of the Tuticorin island group for white Acropora and Porites coral, sort it into building rag, lime-kiln rubble and bead blanks, grade imported scarlet Corallium branches, and shape segments on a bow-driven emery-charged copper saanai wheel kept wet?",
        "expected_slugs": ["technology-shallow-reef-coral-branch-dredging-and-rotary-wheel-abrading"],
    },
    {
        "id": "KYP-02",
        "title": "Technology: Axial Bow-Drill Perforation & Wood-Lap Polishing",
        "query": "How was a Kayalpattinam coral bead set in lac on a thulai-kattai and drilled halfway from each end with a diamond-splinter or emery-fed iron bow drill so the bores meet in the middle, reamed with wire, then polished on a tamarind or poovarasu wooden lap with brick dust and chalk and bag-tumbled with bran?",
        "expected_slugs": ["technology-gemstone-drill-axial-perforation-and-buff-polishing-on-wood-laps"],
    },
    {
        "id": "KYP-03",
        "title": "Artifact: Scarlet Tube Beads & Temple Pavazha Malai",
        "query": "What forms did finished Kayalpattinam scarlet coral take - kuzhal pavazham tube beads, muttai barrel and urundai round beads, Chevvai navaratna cabochons - and how were multi-strand pavazha malai temple necklaces with gold spacers offered to Murugan and Amman and strung on knotted silk?",
        "expected_slugs": ["artifact-tubular-cylindrical-scarlet-pavazham-coral-beads-and-temple-necklaces"],
    },
    {
        "id": "KYP-04",
        "title": "Artifact: Diamond-Tipped Bow Drills & Emery-Charged Copper Wheels",
        "query": "What was in the Kayal pavazha-pattarai tool kit: the vil-thurappanam bow drill with coconut-shell head cup, vaira-munai diamond splinters crimped in split copper tips, double-diamond drills, a soft copper disc charged with kurunthakkal emery on a reciprocating saan wheel, and cast lac-corundum arakku-saanai wheels?",
        "expected_slugs": ["artifact-diamond-tipped-bow-drills-and-emery-charged-copper-lapidary-wheels"],
    },
    {
        "id": "KYP-05",
        "title": "Concept: Calcite-Aragonite Hardness & Abrasion Physics",
        "query": "Why does precious coral of high-magnesium calcite (Mohs 3-3.5) with carotenoid pigment polish glassy while porous aragonite reef coral does not, and how do Preston's law, Archard wear, brittle chipping, two-body versus three-body abrasion and acid dissolution of CaCO3 govern coral bead grinding and polishing?",
        "expected_slugs": ["concept-calcite-aragonite-microcrystalline-hardness-and-polishing-abrasion-physics"],
    },
    {
        "id": "KYP-06",
        "title": "Concept: Gulf of Mannar Fringing Reef & Tamirabarani Estuarine Terroir",
        "query": "What reef and estuary terroir surrounds Kayalpattinam: the 21 Gulf of Mannar coral islands with the Tuticorin group of Vaan Tivu, Koswari, Kariyachalli and Vilanguchalli, shallow fringing and patch reefs beside pearl and chank beds, Tamirabarani silt at Punnakayal stranding Korkai, and coral mining that sank Vilanguchalli?",
        "expected_slugs": ["concept-kayalpattinam-gulf-of-mannar-fringing-coral-reef-and-estuarine-terroir"],
    },
    {
        "id": "KYP-07",
        "title": "Concept: Porunai-Mouth Neithal Trade & West Asian Exchange",
        "query": "How did the Porunai-mouth port shift from Sangam Korkai to Palayakayal and Kayal, with Pliny and the Periplus on Mediterranean coral flowing east, Arab settlers and Marakkayar origins, Marco Polo's Cail and Wassaf's Jamal al-Din horse trade, and a coral-in, pearls-out maritime exchange?",
        "expected_slugs": ["concept-sangam-porunai-mouth-neithal-trade-and-west-asian-maritime-exchange-lore"],
    },
    {
        "id": "KYP-08",
        "title": "Institution: Coral Bead-Makers' Guilds & Maritime Mandis",
        "query": "How was the Kayalpattinam coral bead economy organised: Marakkayar merchant houses importing rough coral with kootu partnerships, hundi credit and jamaat arbitration, Ainnurruvar and Anjuvannam guild models, family artisan streets of graders, drillers, polishers and stringers on yield-based kooli, and finger-sign bargaining under a cloth in the harbour mandi?",
        "expected_slugs": ["institution-kayalpattinam-traditional-coral-bead-makers-guilds-and-maritime-mandis"],
    },
]

# Supplementary probes for the place and text nodes (reported, not counted in the 8/8 gate).
SUPPLEMENTARY_QUERIES = [
    {
        "id": "KYP-S1",
        "title": "Place: Kayalpattinam",
        "query": "Which Gulf of Mannar coral and gem port at lat 8.57 lng 78.13 in Tiruchendur taluk, Thoothukudi District, Marco Polo's Cail, succeeded Korkai and Palayakayal at the Tamirabarani mouth and is home to Marakkayar Tamil Muslims and the coral bead craft?",
        "expected_slugs": ["place-kayalpattinam-ancient-pandya-coral-haven"],
    },
    {
        "id": "KYP-S2",
        "title": "Text: Pattinappalai & Maduraikkanji on Coral and Gem Bazaars",
        "query": "What do Pattinappalai's 'then-kadal muthu kuna-kadal tukir' line and Maduraikkanchi's Korkai divers and naalangadi and allangadi gem markets say about coral, pearls and gemstone bazaars?",
        "expected_slugs": ["text-sangam-pattinappalai-and-maduraikkanji-on-coral-divers-and-gemstone-bazaars"],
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
    print("BENCHMARK: Ancient Tamil Kayalpattinam Sea-Coral (Pavazham) Bead Craft & Maritime Guild Commerce")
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
