#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Ettayapuram Black Cotton Soil Handloom Cotton Saree Weaving,
Natural Indigo Dyeing & Poligar Textile Mandis
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "ETY-01",
        "title": "Karisal Medium-Staple Cotton Warping & Fermented Natural Indigo Dyeing",
        "query": "How did Ettayapuram weavers prepare and dye their yarn: rainfed Karunganni karisal cotton spun on the rattai, warps laid on iron rods in the street and sized with rice kanji using korai-root brushes, then dipped fifteen to thirty times in an earthen avuri indigo pot sunk in the ground, fed with palm jaggery and lime or uvar mann soda until the yellow-green liquor grows a coppery flower?",
        "expected_slugs": ["technology-karisal-medium-staple-cotton-warping-and-fermented-natural-indigo-dyeing"],
    },
    {
        "id": "ETY-02",
        "title": "Pit-Loom Shuttle & Treadle (Tappet) Shedding and Solid Korvai Cotton Border Weaving",
        "query": "How is a heavy cotton saree woven on an Ettayapuram kuzhi thari pit loom, with heddle shafts tied to treadles in the pit for tappet shedding, throw shuttle versus fly shuttle picking, and a solid red korvai border on an indigo body made with three shuttles per pick whose wefts interlock in a zigzag seam with gopuram teeth?",
        "expected_slugs": ["technology-pit-loom-shuttle-tappet-shedding-and-solid-korvai-cotton-border-weaving"],
    },
    {
        "id": "ETY-03",
        "title": "Ettayapuram Deep-Indigo & Madder-Striped Cotton Sarees and Dhotis",
        "query": "What did the finished Ettayapuram handloom cloths look like: near-black karu neelam indigo working sarees, red stripes from chay root and Morinda on alum, indigo and red pulli kattam checks, white vetti dhotis with coloured borders, korvai wedding koorai sarees, and how did buyers judge their weight and fastness?",
        "expected_slugs": ["artifact-ettayapuram-deep-indigo-and-madder-striped-cotton-sarees-and-dhotis"],
    },
    {
        "id": "ETY-04",
        "title": "Indigo Reduction, Leuco-Vat Chemistry & Cotton Cellulose Dye Fixation",
        "query": "What is the chemistry of a fermented indigo vat: indican hydrolysis to indoxyl, reduction of insoluble indigotin to soluble leuco-indigo at pH 10 to 11.5 by alkaliphilic bacteria fed on jaggery, low substantivity on swollen cotton cellulose so the dye is trapped physically after air oxidation without a mordant, compared with alizarin chelated by alum on myrobalan-treated cotton?",
        "expected_slugs": ["concept-indigo-reduction-leuco-vat-chemistry-and-cotton-cellulose-dye-fixation"],
    },
    {
        "id": "ETY-05",
        "title": "Bharathiyar's Freedom Poetry, Court Patronage & the Devanga-Kaikkolar Weaving Heritage",
        "query": "How are Subramania Bharathiyar, born at Ettayapuram in 1882 and given the title Bharati by the court poets, and Muthuswami Dikshitar, who died there on Deepavali 1835, connected to the zamindar's patronage and to the Devanga and Kaikkolar weaving communities, Swadeshi cloth and the Bharata Desam line about silk and cotton garments heaped like hills?",
        "expected_slugs": ["concept-bharathiyar-freedom-poetry-patronage-and-devanga-kaikkolar-weaving-heritage"],
    },
    {
        "id": "ETY-06",
        "title": "Ettayapuram Traditional Handloom Weavers' Guilds & Poligar Textile Mandis",
        "query": "How was the cotton handloom trade of Ettayapuram organised: Devanga and Kaikkolar street councils under headmen, mudalali master weavers putting out yarn for piece wages, the poligar's thari irai loom tax and shandy dues, weekly cloth mandis at Kovilpatti and Kayathar, East India Company buying at Tuticorin, and Co-optex weavers' cooperative societies with the free dhoti-saree scheme?",
        "expected_slugs": ["institution-ettayapuram-traditional-handloom-weavers-guilds-and-poligar-textile-mandis"],
    },
    {
        "id": "ETY-07",
        "title": "Ettayapuram: Ancient Pandya Cotton Weaving Haven of the Karisal Plains",
        "query": "Which town at lat 9.1500 lng 77.9900 in Thoothukudi district, east of Kovilpatti and west of Vilathikulam on the Vaippar basin black-soil plains, was the seat of the Ettappa Nayakkar palayam, holds Bharathiyar's birthplace house and Dikshitar's samadhi, and has weavers' streets with pit looms?",
        "expected_slugs": ["place-ettayapuram-ancient-pandya-cotton-weaving-haven"],
    },
    {
        "id": "ETY-08",
        "title": "Poligar Chronicles & Muthuswami Dikshitar Kriti Records on Ettayapuram Weavers",
        "query": "Which written sources can a historian use to study Ettayapuram and its weavers: Mackenzie kaifiyats and poligar genealogies, Caldwell's History of Tinnevelly and Pate's Gazetteer, Dikshitar's last kriti Meenakshi Me Mudam Dehi, Subbarama Dikshitar's Sangita Sampradaya Pradarsini printed at Ettayapuram in 1904, and what these records fail to say about weaving?",
        "expected_slugs": ["text-poligar-chronicles-and-muthuswami-dikshitar-kriti-records-on-ettayapuram-weavers"],
    },
]


def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]


def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Ettayapuram Karisal Cotton Handloom Weaving, Natural Indigo Dyeing & Poligar Textile Mandis")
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
