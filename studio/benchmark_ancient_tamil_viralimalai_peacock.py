#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Viralimalai Wild Peacock Feather Whisk (Mayilpeeli Chauri),
Cane-Framed Fan Weaving & Murugan Temple Regalia.

8 retrieval probes (VRP-01 .. VRP-08) against rag_chunks, spanning all six node categories
(technology, artifact, concept, institution, place, text); requires 8/8 Top-1.
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "VRP-01",
        "title": "Technology: Molted Feather Sorting & Silver-Wire Binding",
        "query": "How are naturally molted peacock feathers gathered under roost trees at Viralimalai, graded by eye condition and barbule length, and bound into a temple chauri with a tight spiral of silver wire around a rattan core before seating in the ferrule?",
        "expected_slugs": ["technology-molted-peacock-feather-sorting-and-silver-wire-bundle-binding"],
    },
    {
        "id": "VRP-02",
        "title": "Technology: Cane-Hoop Alavattam Weaving & Rosewood Handles",
        "query": "How is a rattan cane rod soaked and heat-bent into a hoop with a scarf joint, fitted with radial split-cane spokes and woven in rings to make a processional alavattam fan, then mounted on a turned and carved rosewood handle?",
        "expected_slugs": ["technology-cane-hoop-fan-weaving-and-carved-rosewood-handle-assembly"],
    },
    {
        "id": "VRP-03",
        "title": "Artifact: Viralimalai Mayilpeeli Chauris & Alavattam Fans",
        "query": "What peacock-feather regalia are used at the Viralimalai Murugan temple - the silver-ferruled mayilpeeli chauri waved at deeparadhanai, alavattam fan-standards carried in procession and peacock kavadi bundles - and what marks a good piece?",
        "expected_slugs": ["artifact-viralimalai-iridescent-mayilpeeli-chauris-and-temple-alavattam-fans"],
    },
    {
        "id": "VRP-04",
        "title": "Concept: Structural Coloration & Flexural Compliance",
        "query": "Why are peacock eye-feather colours structural rather than pigment, how does the two-dimensional photonic crystal of melanin rods in the barbules with different lattice spacings make blue, green and brown iridescence, and how does the keratin rachis bend and recover?",
        "expected_slugs": ["concept-structural-coloration-barbule-melanin-crystal-optics-and-flexural-compliance"],
    },
    {
        "id": "VRP-05",
        "title": "Concept: Viralimalai Granite Hillock & Peacock Roosting Terroir",
        "query": "What granite inselberg, thorn scrub of Acacia and Prosopis, tanks, roosting trees and semi-arid north-east monsoon climate make the Viralimalai area such a good habitat for wild Indian peafowl and a source of shed feathers?",
        "expected_slugs": ["concept-viralimalai-granite-hillock-thorn-forest-sanctuary-and-peacock-roosting-terroir"],
    },
    {
        "id": "VRP-06",
        "title": "Institution: Regalia Craftsmen & Sanctuary Custodians",
        "query": "Who makes and looks after the Viralimalai peacock temple regalia - feather gatherers, binders, cane weavers and silversmiths, the temple and HR&CE department, and the Forest Department and villagers who protect the peacocks?",
        "expected_slugs": ["institution-viralimalai-traditional-temple-regalia-craftsmen-and-sanctuary-custodians"],
    },
    {
        "id": "VRP-07",
        "title": "Place: Viralimalai Cholanadu Peacock Haven",
        "query": "Which Pudukkottai district town at lat 10.60 lng 78.54 on the Tiruchirappalli-Madurai highway, near Kodumbalur's Muvar Koil, has a hill-top Shanmuganathar Murugan temple whose steps are walked by wild peacocks?",
        "expected_slugs": ["place-viralimalai-ancient-cholanadu-peacock-haven"],
    },
    {
        "id": "VRP-08",
        "title": "Text: Thirumurugarruppadai, Sangam Poems & Thiruppugazh on Peacocks",
        "query": "What do Sangam Kurinji poems about peacocks dancing at the coming of rain, the Purananuru story of Pekan covering a peacock with his shawl, Nakkeerar's Thirumurugarruppadai and the epics' whisks and fans say about peacocks and royal honours?",
        "expected_slugs": ["text-sangam-thirumurugarruppadai-and-thiruppugazh-on-dancing-peacocks-and-feather-whisks"],
    },
]

# Supplementary probes for the remaining artifact and concept nodes (reported, not counted in the 8/8 gate).
SUPPLEMENTARY_QUERIES = [
    {
        "id": "VRP-S1",
        "title": "Artifact: Silver Ferrules & Rattan Framing Needles",
        "query": "How is the embossed silver ferrule (velli poon) of a peacock whisk made by repousse on lac pitch and chased with vel and peacock motifs, and what bone and brass framing needles, awls and cane gauges do the regalia makers use?",
        "expected_slugs": ["artifact-silver-embossed-whisk-ferrules-and-rattan-framing-needles"],
    },
    {
        "id": "VRP-S2",
        "title": "Concept: Arunagirinathar's Thiruppugazh & Mayil Vaganam Lore",
        "query": "How was Arunagirinathar guided by Murugan to Viralimalai to sing Thiruppugazh, and what is the Kanda Puranam story of Surapadman split by the vel into the peacock mount and the cock banner praised in the Mayil Viruttam?",
        "expected_slugs": ["concept-arunagirinathar-thiruppugazh-hymns-and-murugan-peacock-mount-mayil-vaganam-lore"],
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
    print("BENCHMARK: Ancient Tamil Viralimalai Mayilpeeli Chauri, Cane Alavattam Weaving & Murugan Regalia")
    print(f"Model: {MODEL_NAME} | Dimension: 1024 | Total Queries: {len(BENCHMARK_QUERIES)}")
    print("=" * 80)

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    passed = sum(run_probe(cur, item) for item in BENCHMARK_QUERIES)
    total = len(BENCHMARK_QUERIES)

    print("-" * 80)
    print("Supplementary (tools / Thiruppugazh-lore) probes:")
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
