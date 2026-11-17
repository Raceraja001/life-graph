#!/usr/bin/env python3
"""
Benchmark: Ancient Cauvery Delta Heirloom Samba Paddy Agronomy & Desi Landrace Conservation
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
        "id": "SMB-01",
        "title": "Naatru-Medai Nursery, Puddling, Kolingi Green Manure & 25-Day Transplanting",
        "query": "Which Samba paddy technology raises seedlings on Naatru-Medai nursery beds, puddles flooded clay with iron-shod ploughs and Parambu levelers, tramples Kolingi Tephrosia purpurea, Sesbania rostrata and Pungam green-leaf manure into the mud, and hand-transplants 25-day seedlings?",
        "expected_slugs": [
            "technology-cauvery-delta-samba-puddle-transplanting-and-green-leaf-manuring"
        ]
    },
    {
        "id": "SMB-02",
        "title": "Kathir-Arikkai Seed Panicles, 12 Percent Moisture & Vaikkol-Pattarai Straw Silos",
        "query": "How was heirloom seed paddy selected by Kathir-Arikkai panicle cutting, sun-dried on the Kalam to 12 percent moisture, and stored in twisted-straw Vaikkol-Pattarai Morambu cylinders with neem and Nochi Vitex leaves against rice weevils?",
        "expected_slugs": [
            "technology-heirloom-seed-selection-straw-pattarai-storage-and-desiccation"
        ]
    },
    {
        "id": "SMB-03",
        "title": "Babul Parambu Plank, Kozhu Steel Plough Share & Serrated Arival",
        "query": "What tools include a heavy babul or tamarind wood Parambu leveling plank dragged by paired bullocks with the ploughman standing on it, an ox plough with a forged high-carbon steel Kozhu share, and a serrated iron Arival sickle?",
        "expected_slugs": [
            "artifact-traditional-wooden-parambu-levelers-iron-ploughs-and-sickles"
        ]
    },
    {
        "id": "SMB-04",
        "title": "Bridegroom Mappillai Samba, Emperor's Karuppu Kavuni & Biryani Seeraga Samba",
        "query": "Which heirloom rice grains include iron and zinc-rich red Mappillai Samba fed to bridegrooms lifting the Ilavatta Kal stone, pitch-black Karuppu Kavuni emperor's rice, and cumin-shaped fragrant Seeraga Samba used in Dindigul and Ambur biryani?",
        "expected_slugs": [
            "artifact-heirloom-samba-grains-mappillai-samba-karuppu-kavuni-and-seeraga-samba"
        ]
    },
    {
        "id": "SMB-05",
        "title": "Oxidized Surface Zone, Gleyed Fe(II) Clay, Azolla-Anabaena & 30-50 kg N",
        "query": "What soil chemistry concept explains a thin oxidized surface zone over bluish-grey gleyed anaerobic clay with redox potential below -100 mV reducing ferric iron, while cyanobacteria and Azolla-Anabaena symbiosis fix 30 to 50 kg nitrogen per hectare without synthetic fertiliser?",
        "expected_slugs": [
            "concept-alluvial-clay-anaerobic-redox-chemistry-and-biological-nitrogen-fixation"
        ]
    },
    {
        "id": "SMB-06",
        "title": "Cyanidin-3-Glucoside, Peonidin, ORAC Above Blueberries & Alpha-Glucosidase",
        "query": "What nutritional concept explains pigmented rice bran rich in cyanidin-3-glucoside, peonidin-3-glucoside, proanthocyanidins and ferulic acid with ORAC antioxidant values exceeding blueberries, inhibiting alpha-glucosidase to blunt postprandial glucose spikes and suppressing NF-kB vascular inflammation?",
        "expected_slugs": [
            "concept-pigmented-rice-pericarp-anthocyanins-and-proanthocyanidin-nutritional-pharmacology"
        ]
    },
    {
        "id": "SMB-07",
        "title": "Vellamai, Kalam Pattu Threshing Songs & Overflowing Pongal Pot",
        "query": "Which Marutham cultural concept of Vellamai prosperity covers Porunararruppadai and Perumpanarruppadai golden sheaves, bullocks treading sheaves on the Kalam to Kalam Pattu threshing songs, and boiling new rice in a clay pot for Thai Pongal and Mattu Pongal offerings to the bullocks?",
        "expected_slugs": [
            "concept-sangam-marutham-vellamai-agrarian-prosperity-and-kalam-harvest-rituals"
        ]
    },
    {
        "id": "SMB-08",
        "title": "Tiruvarur Tail-End Delta, Adhirangam Nel Thiruvizha & Nel Jayaraman",
        "query": "Which Tiruvarur district tail-end delta town at lat 10.5333 lng 79.6500 near Muthupet hosts the Adhirangam Nel Thiruvizha paddy festival begun by Nel Jayaraman, giving farmers 2 kg of traditional rice landrace seed to return 4 kg?",
        "expected_slugs": [
            "place-thiruthuraipoondi-ancient-cauvery-delta-samba-paddy-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Cauvery Delta Heirloom Samba Paddy Agronomy & Desi Landrace Conservation")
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
