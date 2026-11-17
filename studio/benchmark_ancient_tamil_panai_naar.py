#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Palm Fiber Panai Naar Rope-Twisting, Cording & Fish Trap Craft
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
        "id": "PNR-01",
        "title": "Mattai Soaking, Thappu-Kattai Mallet Beating on Stone Anvils & Iron Seppu Hackling",
        "query": "How is palmyra fiber extracted from the mattai petiole and leaf-stalk base of Borassus flabellifer by soaking green frond bases in brackish pits to loosen the parenchyma pith, beating the sodden stalk with heavy wooden thappu-kattai mallets on flat stone anvils, and dragging the hanks through iron spike hackle combs (seppu) to separate coarse dark-brown bristle fiber from pliable inner cording fiber?",
        "expected_slugs": [
            "technology-palmyra-stalk-vascular-fiber-extraction-beating-and-hackling"
        ]
    },
    {
        "id": "PNR-02",
        "title": "Thigh-Rolled Two-Strand Naattu Naar Kayiru & Hexagonal Twining of Koodu Traps",
        "query": "Which wheel-less craft rolls two teased slivers of panai naar between open palms and against the bare thigh to lock a high-twist water-shedding double-ply naattu naar kayiru, splicing in fresh fiber endlessly, and then twines those cords in open hexagonal mesh around hoop frames into conical and box koodu traps with inward non-return funnel mouths for submerged estuarine and coral reef fishing?",
        "expected_slugs": [
            "technology-manual-two-strand-panai-naar-cord-twisting-and-fish-trap-weaving"
        ]
    },
    {
        "id": "PNR-03",
        "title": "Koodu Non-Return Funnel Traps, Buoyant Creels & Granite-Weighted Crayfish Pots",
        "query": "What submerged gear made of stiff hackled palmyra fiber includes non-return funnel traps called koodu or kuruthu whose converging spiked throat lets fish and mud crabs push in but never back out, buoyant floating creels and keep-baskets that hold the catch alive beside the canoe, and granite-weighted benthic crayfish and lobster pots marked with palm-stalk floats and lifted at slack tide?",
        "expected_slugs": [
            "artifact-woven-submerged-panai-naar-fish-traps-crayfish-pots-and-creels"
        ]
    },
    {
        "id": "PNR-04",
        "title": "Palmyra Vadam Mooring Hawsers, Kavalai Picottah Well Ropes & Mookkanangayiru Leads",
        "query": "Which heavy cordage laid from palmyra petiole fiber comprises thick three and four strand vadam mooring hawsers that tether lashed-log catamarans and coasting dhows to beach stakes against breaking high surf, kavalai kayiru water-drawing ropes running over the picottah well-lift pulley without chafing through, and plaited mookkanangayiru nose-ropes and halter-leads for bullocks and buffalo?",
        "expected_slugs": [
            "artifact-heavy-maritime-palm-fiber-mooring-hawsers-and-cattle-lead-ropes"
        ]
    },
    {
        "id": "PNR-05",
        "title": "40-45% Lignin in Borassus Petiole Fiber, Teredo Shipworm Resistance & Wet Tensile Retention",
        "query": "Why does Borassus flabellifer petiole fiber with its unusually high 40 to 45 percent lignin fraction encrusting cellulose microfibrils and thick multi-layered secondary cell walls retain wet tensile strength and stiffness, block marine boring shipworms like Teredo and starve microbial cellulolytic enzymes, so palmyra cordage and submerged traps outlast untreated cotton, jute and sunn hemp by multiple seasons?",
        "expected_slugs": [
            "concept-lignocellulosic-tensile-strength-and-saltwater-biodegradation-resistance"
        ]
    },
    {
        "id": "PNR-06",
        "title": "Teri Kaadu Red Dune Geomorphology & Planted Palmyra Windbreak Shelterbelt Hedgerows",
        "query": "How do dense natural stands and deliberately planted palmyra shelterbelt hedgerows set in rows across the prevailing south-west wind in the red Teri Kaadu sand dune country around Kulasekharapatnam and Tiruchendur break wind at ground level with their crowns and fibrous stalk litter, arrest coastal sand drift, anchor shifting dune faces with root mats and survive high atmospheric salt spray?",
        "expected_slugs": [
            "concept-teri-dune-littoral-ecosystems-and-windbreak-palmyra-hedgerows"
        ]
    },
    {
        "id": "PNR-07",
        "title": "Closed-Loop Neithal Household: Petiole Fiber Gear, Frond Mat-Sails, Thatch and Palm Sap Food",
        "query": "What socio-ecological symbiosis let neithal shore fishing communities live off a single tree by using every part of the palmyra in a closed loop, twisting petiole fiber into their cordage, traps and net lines, plaiting fronds into catamaran mat-sails, roof thatch and wall screens, cutting trunk timber for rafters and outriggers, and taking inflorescence sap and nungu fruit as household nourishment with nothing bought and nothing wasted?",
        "expected_slugs": [
            "concept-traditional-artisanal-neithal-coastal-fishery-and-subsistence-cording"
        ]
    },
    {
        "id": "PNR-08",
        "title": "Kulasekharapatnam, Pandya Gulf of Mannar Port of Palm Fiber, Teri Dunes and Mutharamman Dasara",
        "query": "Which historic coastal port and pilgrimage town in Thoothukudi district on the Gulf of Mannar at lat 8.4000 lng 78.0500, named for the Pandya king Kulasekhara and known for its Mutharamman temple Dasara festival, lies amid dense palmyra forests and rolling red Teri sand dunes as the hereditary home of palm-fiber beating, hackling and cording craft?",
        "expected_slugs": [
            "place-kulasekharapatnam-ancient-pandya-palm-fiber-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Palm Fiber Panai Naar Rope-Twisting, Cording & Fish Trap Craft")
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
