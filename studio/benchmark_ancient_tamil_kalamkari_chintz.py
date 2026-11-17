#!/usr/bin/env python3
"""
Benchmark: Batch 60 - Ancient Coromandel Kalamkari, Wax-Resist Chintz & Natural Mordant Dyeing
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
    "id": "KAL-01",
    "title": "Kasim iron acetate fermentation and alum-chayroot red painting",
    "query": "How is kasim made by steeping rusted scrap iron, horseshoes and nails 15-20 days in jaggery water with palm toddy, drawn as karuppu black with a bamboo kalam, followed by painting gum-thickened alum (padikaram) and boiling in a copper vessel with chayroot so red develops only where alum lies?",
    "expected_slugs": [
      "technology-kalamkari-iron-acetate-black-mordant-fermentation-and-alum-red-painting"
    ]
  },
  {
    "id": "KAL-02",
    "title": "Beeswax-dammar resist, cold indigo dipping and riverbank bleaching",
    "query": "How was a hot resist of beeswax (thaen-mezhugu) and dammar (kungiliyam) at 4:1 plus clay-and-gum paste applied before cold dipping in a lime-and-jaggery fermented avuri indigo vat, then boiled off, skimmed for reuse and sun-and-dung bleached on Kaveri and Vettar riverbank sand?",
    "expected_slugs": [
      "technology-wax-and-clay-resist-indigo-vat-immersion-and-riverbank-bleaching-technology"
    ]
  },
  {
    "id": "KAL-03",
    "title": "Alizarin bidentate chelation and Al-Ca lake on cellulose",
    "query": "How does alizarin (1,2-dihydroxy-9,10-anthraquinone) chelate Al3+ through its 1-hydroxyl and 9-carbonyl in a six-membered ring, with Ca2+ bridging an aluminium-calcium-alizarin lake bonded to cotton cellulose through a tannin galloyl bridge, and how does HPLC find lucidin and rubiadin?",
    "expected_slugs": [
      "concept-alizarin-chelation-alum-mordanting-and-cotton-cellulose-bonding-chemistry"
    ]
  },
  {
    "id": "KAL-04",
    "title": "Fustat fragments, sarasa, VOC Pulicat and chintz iconography",
    "query": "Trace Coromandel chintz exports from Periplus-era Kaveripattinam to Fustat and Quseir al-Qadim fragments, tree-of-life palampores and Japanese sarasa, VOC and EIC factories at Pulicat and Porto Novo, and iconography of yali and hamsa borders shared with Nayaka murals.",
    "expected_slugs": [
      "concept-sangam-and-medieval-coromandel-chintz-export-trade-and-textile-iconography"
    ]
  },
  {
    "id": "KAL-05",
    "title": "Kadukkai buffalo-milk priming and chebulagic tannins",
    "query": "Why is cotton scoured in goat dung water and steeped in powdered kadukkai (Terminalia chebula) in buffalo milk, so chebulagic and chebulinic ellagitannins and corilagin prime the fibre and casein-fat film slows capillary wicking to stop kasim and alum lines bleeding?",
    "expected_slugs": [
      "concept-kadukkai-myrobalan-pre-treatment-and-tannic-acid-fiber-priming-biochemistry"
    ]
  },
  {
    "id": "KAL-06",
    "title": "Split-nib bamboo kalam with wool reservoir and teak blocks",
    "query": "Describe the 15-20 cm tapered bamboo or date-palm kalam with a split nib and a wool or hair pad tied 2-3 cm above the point as an ink reservoir squeezed to meter capillary flow, the metal-tipped wax kalam, and deep-carved teak printing blocks with corner pins.",
    "expected_slugs": [
      "artifact-tapered-bamboo-kalam-pens-wool-reservoir-tips-and-teak-printing-blocks"
    ]
  },
  {
    "id": "KAL-07",
    "title": "Kodali Karuppur zari brocade woven then kalamkari painted",
    "query": "Kodali Karuppur near Kumbakonam: royal hybrid sari first woven with gold zari brocade borders and buttas, then kalam-painted, wax-resisted and indigo and chayroot dyed between the gold, made for the Thanjavur Maratha court.",
    "expected_slugs": [
      "place-kodali-karuppur-ancient-chola-wax-resist-and-kalamkari-haven"
    ]
  },
  {
    "id": "KAL-08",
    "title": "Ezhuthu-p-pudavai painters, temple tiru-p-parivattam endowments",
    "query": "How did hereditary chayakkarar dyers and chitrakarar painters of ezhuthu-p-pudavai, with Kaikkolar weavers and Ainnurruvar merchants, rely on temple endowments in paddy or gold for tiru-p-parivattam and vastra-dana renewal of tirai screens and kodi banners?",
    "expected_slugs": [
      "institution-ezhuthup-pudavai-artisan-guilds-and-temple-vastra-painting-patronage"
    ]
  }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Batch 60 - Ancient Coromandel Kalamkari, Wax-Resist Chintz & Natural Mordant Dyeing")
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
