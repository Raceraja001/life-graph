#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Palm Leaf Fan Panai Visiri & Handloom Bamboo Splint Weaving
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
        "id": "VIS-01",
        "title": "Cold Tamarind Limbering, Thread-and-Stylus Compass Disc Trimming & Radial Splint Pinning with Oram Kattu Hem",
        "query": "How is the rigid circular hand fan blank prepared at Lalgudi by shade-wilting the half-opened palmyra fan frond two days on a rope line and limbering it in cold tamarind water instead of a turmeric cauldron, laying it on a portia wood trimming block to scribe a true circle with a pivoted thread-and-stylus compass pegged at the petiole knuckle, cutting the disc free with a crescent chisel so every segment tip ends on one radius, driving eighteen to twenty-four split bamboo splints inward as radial pins seated in the midrib grooves, and binding the raw edge with a doubled calico oram kattu border hemmed in running saddle stitch and sized with rice-starch kanji?",
        "expected_slugs": [
            "technology-palmyra-frond-segmentation-circular-trimming-and-bamboo-splint-pinning"
        ]
    },
    {
        "id": "VIS-02",
        "title": "Three Cold Dye Vats, Two-Over-Two Twill Check, Peened Brass Pivot Rivet & Eighteen-Gore Madi Visiri",
        "query": "Which Lalgudi stage turns a plain pinned leaf disc into a coloured lattice on a working joint by steeping bleached strips in three cold vats of indigo blue, catechu brown and lac red, interlacing them over the blank in a two-over-two twill check whose offset courses throw up chevron, diamond and concentric ring bands, jointing two leaf plates at the hub with a turned brass pivot rivet through a teak ferrule peened over a cup washer so the plate holds any angle by friction across a hundred-and-eighty-degree sweep from closed baton to open disc, and assembling the folding madi visiri from eighteen gores on a naar guide cord with a thread-stop detent?",
        "expected_slugs": [
            "technology-intricate-colored-palm-leaf-folding-and-swiveling-visiri-assembly"
        ]
    },
    {
        "id": "VIS-03",
        "title": "One-Span Vatta Kai Visiri, Baton-Folding Swivel Fan, Two-Hand Pankha, Crank-and-Gut-Belt Rotor & Rope-Pulled Punkah Blade",
        "query": "What finished fan range runs from the plain one-span vatta kai visiri leaf disc on a stub haft sold by the dozen for the kitchen hearth, to the swiveling wooden-handled fan whose brass-riveted plate folds down along the teak handle into a waistband baton and opens with one thumb push, to the three-to-four-span two-hand pankha gripped by both wrists to drive the winnowing floor breeze, to the hand-cranked geared pedestal fan whose leaf-bladed rotor was spun by crank and gut belt to cool a weaving shed, to the great royal punkah blade hung on ceiling cords with a frilled calico valance and pulled on a long rope by a puller seated outside the hall?",
        "expected_slugs": [
            "artifact-traditional-circular-hand-cranked-and-swiveling-panai-visiri-fans"
        ]
    },
    {
        "id": "VIS-04",
        "title": "Bow-Lathed Lotus-Bud Teak Handle, Cold-Upset Brass Rivet on the Peening Anvil & Triangular Calico Hemming Needle",
        "query": "Which hard fittings and bench tools of the Lalgudi fan trade are bought from four other crafts, including the carved teakwood handle turned on a bow lathe with a lotus-bud finial and a chip-carved waisted grip mortised at the head for the leaf plate, the turned brass pivot rivet with cup washer and burr upset cold on a small peening anvil with a ball hammer and sold in three shank lengths for single plate, double plate and gore stack, the triangular-section calico hemming needle and curved leather needle that carry palmyra naar twine through four thicknesses of border cloth with a brass thimble ring and a bone bodkin, and the crescent trimming chisel, splint-splitting froe and beeswax block?",
        "expected_slugs": [
            "artifact-carved-teak-fan-handles-brass-pivot-rivets-and-border-hemming-needles"
        ]
    },
    {
        "id": "VIS-05",
        "title": "Impulsively Started Plate Starting Vortex, Added-Mass Thrust, Vortex Ring Entrainment & Wet-Bulb Depression Ceiling",
        "query": "Why does a stiff pinned leaf plate cool a body better than its size suggests, where each hand stroke is an impulsively started low Reynolds number plate motion shedding a starting vortex off the trailing edge and rolling a counter-rotating tip vortex pair off the rim so the added-mass reaction of the accelerated air slug is the thrust the wrist feels, a flexing plate spills its circulation and moves almost no air, the jet leaves as a puffed vortex ring entraining still room air, and on the skin convective stripping of the saturated boundary layer plus sweat evaporation at the latent heat of vaporisation gives a two-to-four degree apparent temperature drop capped by the day's wet-bulb depression?",
        "expected_slugs": [
            "concept-rotational-aerodynamic-vortex-generation-and-evaporative-cooling-physics"
        ]
    },
    {
        "id": "VIS-06",
        "title": "Kaveri-Coleroon Doab Vandal Loam, Inherited Boundary Palmyras over a Leaf Belt & Three-Year Coppiced Levee Bamboo",
        "query": "What material terroir settled a fan craft in the narrow doab tongue between the Kaveri and the Coleroon, where a deep silt-clay vandal loam of high base saturation grows rice in the fields while every bund and boundary line above it carries a palmyra that is never planted as a plantation but inherited as a boundary marker so supply is spread over thousands of single trees rather than one landlord's grove, where the belt is a leaf belt and not a toddy belt so fronds are cut on the fan maker's schedule and not the tapper's, and where thorny Bambusa bambos clumps on the seasonally flooded levee are coppiced on a three-year rotation for dense-noded splint culm and fine scouring river sand?",
        "expected_slugs": [
            "concept-lalgudi-kaveri-alluvial-delta-palmyra-groves-and-riverine-bamboo-terroir"
        ]
    },
    {
        "id": "VIS-07",
        "title": "Left-Shoulder Bearer Timing the Stroke to the Exhale, Vyajana Upachara After Abhishekam & the Raised Fan over the Threshing Floor",
        "query": "What etiquette governs who may raise a fan, over whom and at what tempo, where the Sangam courtly convention makes it a mark of rank held by another hand with the bearer standing at the left shoulder of the seated patron, timing the stroke to the exhale and never letting the plate rise above the crown of the head, where a fan passed to a departing guest or bride is a formal courtesy object and one refused to a suppliant a recorded insult, where temple service places it in the vyajana upachara of the sixteen-fold ministration raised only after abhishekam and alankaram in slow strokes answering the bell and handed over at ward boundaries in the Chithirai car festival relay, and where the raised fan signals the winnowing breeze while the laid-down fan ends the day's work?",
        "expected_slugs": [
            "concept-sangam-courtly-kavari-visiri-breeze-and-temple-pankah-fan-ministrations"
        ]
    },
    {
        "id": "VIS-08",
        "title": "Lalgudi at lat 10.8700 lng 78.8200: Leaf-Working Streets of Trimming Blocks and Dye Vats, Ayacut Boundary Palms and the Summer Fan Bazaar",
        "query": "Which marutham taluk seat at lat 10.8700 lng 78.8200 in Tiruchirappalli district, set in the doab tongue between the Kaveri and the Coleroon in the rice heart of ancient Chola-Nadu, is taken not as a temple or music town but as the hereditary seat of the palmyra leaf hand fan, its leaf-working streets keeping portia wood trimming blocks and cold dye vats where discs are compass-scribed, splint-pinned and hemmed in dyed lattice, its raw material the thousands of boundary palmyras on the field bunds of the surrounding ayacut rather than any single grove, its splint supply the thorny bamboo clumps on the Coleroon levee behind the town, and its weekly shandy the summer fan bazaar of the central delta sending tied dozens by cart and rail to the Vaikasi fairs?",
        "expected_slugs": [
            "place-lalgudi-ancient-cholanadu-visiri-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Palm Leaf Fan Panai Visiri & Handloom Bamboo Splint Weaving")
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
