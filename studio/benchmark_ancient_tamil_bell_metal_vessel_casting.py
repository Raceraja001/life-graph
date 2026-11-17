#!/usr/bin/env python3
"""
Benchmark for Batch 64 Corpus 2:
Ancient Tamil Bell-Metal Vessel Casting & Vengala-Paathiram Metallurgy (VNG-01..08)
"""

import sys
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"

BENCHMARK_QUERIES = [
    {
        "id": "VNG-01",
        "title": "High-Tin Bell-Metal Alloy Smelting & Crucible Pyrometry",
        "query": "How is high-tin bronze vengalam smelted using a precise 78:22 copper to tin ratio inside refractory clay moosai crucibles at 1050 degrees Celsius for acoustic resonance?",
        "expected_slugs": ["technology-high-tin-bell-metal-alloy-smelting-and-crucible-pyrometry"]
    },
    {
        "id": "VNG-02",
        "title": "Ancient Nachiarkoil Ornamental Lost-Wax Brass Kamakshi Vilakku",
        "query": "Describe the lost-wax casting and design of the Nachiarkoil Kamakshi Vilakku oil lamp featuring the Gaja-Lakshmi prabhavali arch and five directional wick spouts.",
        "expected_slugs": ["artifact-ancient-nachiarkoil-ornamental-lost-wax-brass-kamakshi-vilakku"]
    },
    {
        "id": "VNG-03",
        "title": "Riverine Alluvial Loam Mold Compaction & Venting Technology",
        "query": "How does the fine alluvial river silt vandu man of the Cauvery basin near Nachiarkoil provide ideal mold compaction and steam venting for liquid metal casting?",
        "expected_slugs": ["technology-riverine-alluvial-loam-mold-compaction-and-venting-technology"]
    },
    {
        "id": "VNG-04",
        "title": "Resonant Acoustic Ceremonial Uruli & Kinnam Culinary Vessel",
        "query": "What are the culinary and acoustic properties of the bell-metal cooking uruli and kinnam bowl engineered with thick rims and golden resonant ringing sustain?",
        "expected_slugs": ["artifact-resonant-acoustic-ceremonial-uruli-and-kinnam-culinary-vessel"]
    },
    {
        "id": "VNG-05",
        "title": "Ancient Chola Nachiarkoil Vengala Kammalar Metallurgical Guild",
        "query": "What was the role of the Kammalar metallurgical artisan guild in Nachiarkoil during Chola times in regulating bronze alloy ratios and training apprentice founders?",
        "expected_slugs": ["institution-ancient-chola-nachiarkoil-vengala-kammalar-metallurgical-guild"]
    },
    {
        "id": "VNG-06",
        "title": "Ancient Nachiarkoil Bell-Metal & Brass Haven",
        "query": "Where is the historic bell-metal and brass craft haven of Nachiarkoil located along the Thirumalairajan river in the Cauvery delta near Kumbakonam?",
        "expected_slugs": ["place-nachiarkoil-ancient-chola-bell-metal-vengalam-haven"]
    },
    {
        "id": "VNG-07",
        "title": "Sonorous Acoustic Damping & Martensitic Quenched Bronze Mechanics",
        "query": "How does rapid water quenching from 700 degrees Celsius produce a ductile beta-martensitic bronze structure with low acoustic damping for sonorous bell ringing?",
        "expected_slugs": ["concept-sonorous-acoustic-damping-and-martensitic-quenched-bronze-mechanics"]
    },
    {
        "id": "VNG-08",
        "title": "Traditional Wooden Mandrel Turning Lathe & Wax Burnishing Tool",
        "query": "How are cast bell-metal vessels mounted onto tamarind wood mandrels on a traditional pattarai lathe to be turned, scraped, and burnished with beeswax?",
        "expected_slugs": ["artifact-traditional-wooden-mandrel-turning-lathe-and-wax-burnishing-tool"]
    }
]

def get_embedding(text):
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=== Running Benchmark: Ancient Tamil Bell-Metal Vessel Casting ===")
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

        top_slug, top_sim = rows[0] if rows else (None, 0.0)
        is_hit = top_slug in expected
        status = "PASS" if is_hit else "FAIL"
        if is_hit:
            passed += 1

        print(f"Query [{qid}]: {qtitle}")
        print(f"  Top-1: {top_slug} (sim: {top_sim:.4f}) -> {status}")
        if not is_hit:
            print(f"  Expected: {expected}")
            print("  Top 5 returned:")
            for r in rows:
                print(f"    - {r[0]} (sim: {r[1]:.4f})")
        print("-" * 60)

    cur.close()
    conn.close()

    accuracy = (passed / total) * 100
    print(f"Benchmark Result: {passed}/{total} passed ({accuracy:.1f}% Top-1 Accuracy)")
    if passed == total:
        print("ALL PROBES PASSED!")
        sys.exit(0)
    else:
        print("FAILURES DETECTED!")
        sys.exit(1)

if __name__ == "__main__":
    main()
