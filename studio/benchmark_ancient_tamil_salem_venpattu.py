#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Salem White Mulberry Silk (Venpattu) Reeling, High-Twist Warp Tensioning
& Ceremonial Dhoti Handloom Weaving
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "SLV-01",
        "title": "Raw White Mulberry Silk Reeling & High-Twist Warp Preparation",
        "query": "How is the yarn for a Salem venpattu dhoti prepared: white bivoltine cocoons from the Salem-Dharmapuri-Krishnagiri belt cooked in near-boiling water and reeled on country charka and cottage basins into 20/22 denier raw silk, thrown into a hard-twisted two-ply organzine paavu warp with a soft oodai weft, degummed in a soap-soda bath and peroxide-whitened to milk-white, then street-warped and sized with Salem tapioca sago starch?",
        "expected_slugs": ["technology-raw-white-mulberry-silk-reeling-and-high-twist-warp-preparation"],
    },
    {
        "id": "SLV-02",
        "title": "Pit-Loom Jacquard Gold Zari Border Insertion & Dhoti Weaving",
        "query": "How do weavers in Ammapet and Gugai in Salem weave a white silk veshti on the kuzhi thari pit loom with a fly-shuttle sley, inserting a gold zari karai border as extra-warp ends from a separate tension beam lifted by a small border jacquard or dobby, with gopuram and mayil motifs, a mundhi zari end band, and lengths of 4 muzham, 8 muzham and 9x5 dhotis with matching angavastrams?",
        "expected_slugs": ["technology-pit-loom-jacquard-gold-zari-border-insertion-and-dhoti-weaving"],
    },
    {
        "id": "SLV-03",
        "title": "Salem Lustrous White Venpattu Dhotis & Ceremonial Angavastrams",
        "query": "What does a Salem Silk GI venpattu veshti look like and how is it used: undyed paal vellai white silk with a gold zari border, single and double veshti and veshti-thundu wedding sets, worn by the mappillai groom, draped as pancha kacham, worn at shashtiabdapoorthi and given as parivattam honour cloth or draped on a guest's shoulders as an angavastram?",
        "expected_slugs": ["artifact-salem-lustrous-white-venpattu-dhotis-and-ceremonial-angavastrams"],
    },
    {
        "id": "SLV-04",
        "title": "Traditional Wooden Silk Reeling Charkhas & Fly-Shuttle Pit Looms",
        "query": "Which wooden tools and looms equip Salem's silk weaving households: the wood-fired country charka reel with its cooking pan, cottage reeling basins, raattinam swifts, kuzhal pirn winders, paavu kambu warping sticks and sizing brushes, and the teak or vaagai pit loom with vizhudhu heddles, achu reed, naadaa fly shuttle and a border jacquard with punched cards?",
        "expected_slugs": ["artifact-traditional-wooden-silk-reeling-chararkhas-and-shuttle-pit-looms"],
    },
    {
        "id": "SLV-05",
        "title": "Sericin-Free Filament Tensile Strength & Pure White Fibroin Crystallinity",
        "query": "Why does degumming white silk for venpattu raise its lustre and softness without ruining strength: how do fibroin Gly-Ala-Gly-Ala-Gly-Ser repeats form beta-sheet crystallites, what is the role of the serine-rich sericin sheath and its pigments, how does twist helix angle affect warp strength and snarling, and why does white silk yellow through tyrosine photo-oxidation?",
        "expected_slugs": ["concept-sericin-free-filament-tensile-strength-and-pure-white-fibroin-crystallinity"],
    },
    {
        "id": "SLV-06",
        "title": "Salem: Ancient Kongunadu Venpattu Haven of the Shevaroy Foothills",
        "query": "Which city at lat 11.6600 lng 78.1400, ringed by the Shevaroy, Jarugumalai, Kanjamalai and Nagaramalai hills with the Thirumanimutharu river flowing through it, the northern gateway of Kongunadu with the Sukavaneswarar and Kottai Mariamman temples, ceded with the Baramahal in 1792, is famous for white silk dhotis woven in Ammapet and Gugai?",
        "expected_slugs": ["place-salem-ancient-kongunadu-venpattu-haven"],
    },
    {
        "id": "SLV-07",
        "title": "Salem Traditional Silk Handloom Weavers' Co-operatives & Dhoti Mandis",
        "query": "How is the Salem silk dhoti trade organised: mudhalaali master weavers advancing silk and zari for kooli piece rates, primary silk handloom weavers' co-operative societies selling through Co-optex, IIHT Salem training, regulated cocoon markets and Surat zari dealers, the Ammapet dhoti mandis in wedding season, and the Salem Silk GI authorised-user register against power-loom imitations?",
        "expected_slugs": ["institution-salem-traditional-silk-handloom-weavers-cooperatives-and-dhoti-mandis"],
    },
    {
        "id": "SLV-08",
        "title": "Kongu Mandala Satakam & Inscriptions on Salem Silk Merchants and Temple Robes",
        "query": "What written sources record Salem's silk weavers and temple cloth: the Kongu Mandala Satakam attributed to Karmegha Kavignar, Sukavaneswarar and Kongu temple inscriptions on Kaikkolar donors, loom taxes and thiru parivattam gifts to deities, Mackenzie kaifiyats, Buchanan's 1807 Journey, Le Fanu's Salem District Manual and Richards' 1918 Salem Gazetteer, and what do they fail to say about venpattu?",
        "expected_slugs": ["text-kongu-mandala-satakam-and-inscriptions-on-salem-silk-merchants-and-temple-robes"],
    },
]


def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]


def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Salem White Mulberry Silk (Venpattu) Reeling, High-Twist Warp & Ceremonial Dhoti Weaving")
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
