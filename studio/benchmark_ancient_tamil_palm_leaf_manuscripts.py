#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Palm-Leaf Manuscripts & Ezhuthani Stylus Calligraphy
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
        "id": "OLA-01",
        "title": "Midrib Slicing, Mud-and-Lime Steeping & Turmeric Fumigation of Odu",
        "query": "Which ancient Tamil technology selected tender yet lignified young Palmyra and Talipot fan leaves, sliced out the midribs, steeped them in tank mud and calcium lime brine, boiled and fumigated them with turmeric against micro-fungal rot, and trimmed them into uniform Odu ribbons with twin guide holes?",
        "expected_slugs": [
            "technology-borassus-flabellifer-frond-curing-ribbon-sizing-and-turmeric-fumigation"
        ]
    },
    {
        "id": "OLA-02",
        "title": "Gundezhuthani & Vaarezharhuthani Incising with Dillenia-Oil Lampblack Inlay",
        "query": "How did Tamil scribes incise letters with Ezhuthani, Gundezhuthani and Vaarezharhuthani tempered steel styluses guided by the left thumbnail without tearing the fibre bundles, then rub lampblack soot mixed with Dillenia or castor oil into the incisions and wipe the leaf clean to leave pitch-black indelible characters?",
        "expected_slugs": [
            "technology-ezhuthani-iron-stylus-incising-and-lampblack-ink-inlaying"
        ]
    },
    {
        "id": "OLA-03",
        "title": "Kambik-Kattu Teak Boards, Kuzhi Holes, Silk Cords & Bone Pins",
        "query": "What manuscript artifact consisted of chuvadi palm-leaf bundles stacked between carved teak or sandalwood Kambik-Kattu cover boards, threaded with waxed cotton or braided silk cords through Kuzhi binding holes and locked by bone pins?",
        "expected_slugs": [
            "artifact-inscribed-chuvadi-palm-leaf-bundles-teak-binding-boards-and-silk-cords"
        ]
    },
    {
        "id": "OLA-04",
        "title": "Dual-Function Stylus with Leaf-Trimming Blade & Soot-Soaked Flannel",
        "query": "What scribe's toolkit included a blacksmith-forged dual-function iron stylus with a razor-sharp leaf-trimming knife blade at one end and a micro-burnished needle point at the other, along with flannel rubbing cloths soaked in Dillenia soot?",
        "expected_slugs": [
            "artifact-forged-steel-ezhuthani-stylus-set-knife-edged-cutters-and-rubbing-cloths"
        ]
    },
    {
        "id": "OLA-05",
        "title": "Longitudinal Vascular Bundles Slit by Horizontal Strokes, Rounded Ductus",
        "query": "What paleographical concept explains that a horizontal stylus stroke parallel to the longitudinal vascular bundles of a palm leaf acts as a wedge that slits and tears it, so Tamil and Vatteluttu ductus evolved circular loops and arcs instead of straight headlines?",
        "expected_slugs": [
            "concept-vatteluttu-and-tamil-rounded-ductus-biomechanics-on-fibrous-substrates"
        ]
    },
    {
        "id": "OLA-06",
        "title": "Cymbopogon Citronella, Neem Oil & Curcuminoids against Lepisma Silverfish",
        "query": "What conservation chemistry concept describes periodic oiling of manuscripts with Cymbopogon nardus citronella, lemon-grass and neem seed oil plus turmeric curcuminoid polyphenols to plasticize dried lignin, inhibit Lepisma saccharina silverfish and preserve leaves over 500 years?",
        "expected_slugs": [
            "concept-citronella-and-curcuminoid-natural-insect-repellence-and-durability"
        ]
    },
    {
        "id": "OLA-07",
        "title": "Thinnai Pallikkoodam Sand-Bed Tracing & Ensuvadi Rote Tables",
        "query": "What Tamil educational tradition had village verandah Thinnai Pallikkoodam children trace letters with a finger on sand beds while chanting, then graduate to incising palm leaves with styluses and memorising Aathichoodi and Ensuvadi arithmetic tables by rote?",
        "expected_slugs": [
            "concept-chuvadi-pedagogical-tradition-thinnai-school-rote-recitation-and-scribing"
        ]
    },
    {
        "id": "OLA-08",
        "title": "Thamirabarani Delta, Nellaiappar Temple Archives & Pothigai Agastya Treatises",
        "query": "Which Thamirabarani delta city beside the Nellaiappar temple, below the Pothigai hills of sage Agastya, was a scribal hub preserving olaichuvadi manuscripts of Sangam grammars, Agathiyar treatises and Saiva Siddhanta texts in temple archives?",
        "expected_slugs": [
            "place-tirunelveli-ancient-thamirabarani-olaimchuvadi-manuscript-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Palm-Leaf Manuscripts & Ezhuthani Stylus Calligraphy")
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
