#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Handloom Silk Saree Weaving, Zari Warp & Korvai Interlocking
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
        "id": "ARN-01",
        "title": "Arani Kuzhi-Thari Sunken Pit Loom, Two Weavers in the Pit Mouth & the Korvai Hand Catch",
        "query": "How do two Arani weavers of the Cheyyar river basin in Tondai-Nadu sit shoulder to shoulder at the mouth of a kuzhi thari sunken pit loom with their legs dropped into the earthen floor pit whose damp sub-floor air keeps the mulberry warp supple, throw three shuttles in sequence on every single pick with one central udal body shuttle and one karai border shuttle entering from each selvedge, then halt the shuttles with the shed still open so the master weaver can reach in and hand-catch the body weft loop around the border weft loop at the colour boundary before the reed beats them home, producing a hand-span a day of Arani handloom silk with a solid contrast temple border and a saw-tooth reku spire edge that has no stitch, no overlap and no glue anywhere along the colour line?",
        "expected_slugs": [
            "technology-pit-loom-korvai-interlocking-and-shuttle-catch-weaving"
        ]
    },
    {
        "id": "ARN-02",
        "title": "Arani Theru-Pavu Street Warping, Rice Kanji Sizing, Jala Cord Canopy Drawboy & Adai Graph Card",
        "query": "Which preparatory and figure-raising trades are carried out in the open lanes of Arani town before a single pick is woven: theru pavu street warping in which a warper walks a side lane again and again laying four to six thousand bouts of dyed mulberry silk between driven wooden pegs, sizes them on the pegs with boiled rice kanji starch, draws every end one by one through its heald eye and the pannai reed slot and beams it under even tension with the heavy abrasive silver-gilt zari ends given their own healds, their own tension weights and a separately beamed slacker bout; and jala harnessing, the canopy of hundreds of looped pattern cords hung above the pit and pulled loop by loop in sequence by a drawboy perched on the loom beam as the hand-knotted analogue ancestor of the punched-card jacquard, with the motif first drafted as a counted adai graph-paper design card giving lift-by-lift instructions?",
        "expected_slugs": [
            "technology-zari-silver-gilt-thread-warping-and-jacquard-precursor-harnessing"
        ]
    },
    {
        "id": "ARN-03",
        "title": "The Light 380-600 Gram Arani Pattu Saree, Kattam Body, Zari Pallu, Pattu Veshti & GI Handloom Mark",
        "query": "Which finished woven goods leave Arani town for the wholesale silk market on Big Bazaar Street: the Arani pattu saree of pure Bombyx mori mulberry silk in six-yard or nine-yard madisar lengths at a comparatively light finished weight of 380 to 600 grams, built as a plain or kattam checked body sprinkled with small buttas and finished with a solid contrast korvai border and a heavier zari pallu in violent colour pairs like arakku lac red on mustard or mayil kazhuthu peacock-neck blue on parrot green; the lighter plain-body everyday and office silk that made the town a volume market; and the men's gold zari bordered pattu veshti dhoti with its matching angavastram shoulder cloth and the temple-border bridal suite, each piece showing an interlocked colour line, a petni-joined pallu, no floats or cut threads on the border reverse and the Handloom Mark issued under the Arani silk saree Geographical Indication?",
        "expected_slugs": [
            "artifact-arani-handloom-pure-mulberry-silk-sarees-and-temple-border-dhotis"
        ]
    },
    {
        "id": "ARN-04",
        "title": "Brass-Shod Rosewood Nadaa Shuttles, Beeswax-Bound Bamboo Pannai Reeds, Mitthi Treadles & Pit Frame",
        "query": "What hardware assemblage made by village carpenters fills an Arani kuzhi thari weaving shed: boat-shaped throw shuttles hollowed from rosewood eetti, karungali ebony or tamarind with brass-shod tips, a steel pirn spindle and a porcupine-quill, buffalo-horn or glass-bead eyelet polished glassy by silk; split-bamboo pannai reed combs of hundreds of fine dents bound in twine set in beeswax or lac and racked in grades by ends per inch; heald shafts of hand-looped cotton eyes hung from lingo pulley rollers under the jala pattern cord canopy; four to six mitthi foot treadles hanging on cords and worked barefoot inside the pit; and the loom carcass of palmyra or casuarina posts rammed into the earth at the corners of the pit carrying a warp beam, a cloth beam with ratchet and pawl, a bamboo temple stretcher, hung stones or brick bundles for let-off tension and a coconut-shell oil cup wedged in the frame?",
        "expected_slugs": [
            "artifact-throw-shuttles-reed-combs-and-wooden-pit-loom-harness-frames"
        ]
    },
    {
        "id": "ARN-05",
        "title": "Capstan Friction in the Threaded Loop Pair, Crimp Interchange Preload & Lapped-Border Pull-Out Failure",
        "query": "Which textile mechanics explains what actually holds a hand-caught contrast colour boundary together when there is no stitch, no adhesive and no overlap: at the body-to-border junction the two wefts form a mutually threaded loop pair so that a pull across the boundary must drag one loop through the other against yarn-on-yarn capstan friction, where the holding force rises exponentially with wrap angle times the coefficient of friction and tension in one leg of the loop multiplies the normal force clamping the other, so the slip threshold climbs with the very force trying to break it and the junction is self-locking; how the reed beat sets an initial preload and crimp interchange tightens the loops further under drape; why a merely lapped or overlapped border carries load only by inter-yarn friction over the lap and fails by progressive creeping pull-out; and why a stiff low-creep degummed fibroin filament at fifty to sixty percent beta-sheet crystallinity with only fifteen to twenty percent extension at break is required so the loop geometry never relaxes out?",
        "expected_slugs": [
            "concept-warp-weft-interlocking-mechanics-and-color-boundary-tensile-integrity"
        ]
    },
    {
        "id": "ARN-06",
        "title": "Cheyyar & Kamandala Naganadhi Sand-Well Hardness, Bicarbonate Buffering of the Degumming Kettle & Luster Rinse",
        "query": "Why does the silk finished at Arani take a particular shine when read as a question of local water: the seasonal Cheyyar or Seyyaru river and the Kamandala Naganadhi draining the Javadi and Jawadhu foothills eastward into the Palar system across the granite-gneiss and red loam country of Tondai-Nadu, whose river-bed sand wells and open dug wells in the Arani silk lanes draw a moderately hard calcium-magnesium bicarbonate water at roughly 180 to 350 ppm total hardness with a mildly alkaline pH of 7.4 to 8.3 and real carbonate buffering capacity that holds an open-pan sericin degumming kettle near pH 9.5 to 10 while soap-nut poovanthi and soda-ash lye strip the 22 to 25 percent gum coat at 90 to 98 degrees Celsius without ever spiking alkaline enough to hydrolyse and permanently dull the filament; how the hardness penalty of insoluble lime-soap scum greys the skein and blocks even dye uptake so the trade splits hard boil water from soft rinse water; and why dyers keep rain-filled tank water for the final luster rinse and time pale shades to the post-monsoon rise of the water table?",
        "expected_slugs": [
            "concept-tondainadu-cheyyar-river-water-mineral-content-and-silk-degumming-terroir"
        ]
    },
    {
        "id": "ARN-07",
        "title": "Kalingam, Thukil & Aruvai as Rank, Paricil Cloth Gifts and the Thari-Irai Loom Levy of Chartered Weaver Corporations",
        "query": "What social history of costly woven drapery in the Tamil country can be traced through one word and one institution: kalingam, the Sangam and post-Sangam term for an expensive imported or finely woven garment length worn only by aristocracy, a word sitting in a precise wardrobe lexicon beside thukil, aruvai, nunnool fine-count cloth and pattadai and denoting the wearer's rank as plainly as an ornament, so that the kalingam of a patron chieftain, the drapery of a Chera or Pandya king, the garment handed to a bard as paricil reward, the cloth of coronation regalia and the vastra draped on a temple bronze are all cloth as visible sovereignty moving as tribute and gift rather than market goods; and the medieval weaving corporations that industrialised that demand, namely the Kaikkolar and Sengundar weaver bodies with their Saliyar and Pattu-Saliyar counterparts who held loom privileges and dedicated weaver quarters under royal charters, paid the per-loom thari-irai levy fixed in stone inscriptions, and sat inside the Ayyavole Ainnurruvar and Thisai Ayirathu Ainnurruvar merchant federations?",
        "expected_slugs": [
            "concept-sangam-aristocratic-kalingam-silk-drapery-and-chola-weaving-guilds"
        ]
    },
    {
        "id": "ARN-08",
        "title": "Arani Town on the Kamandala Naganadhi, Seat of the Maratha-Era Arani Jagir Zamindari",
        "query": "Which silk weaving town of Tiruvannamalai district in northern Tamil Nadu at lat 12.6700 lng 79.2800, set in the marutham wetland country of old Tondai-Nadu on the Kamandala Naganadhi inside the Cheyyar and Palar river basin, within reach of Polur, Vandavasi, Cheyyar, Arcot and Vellore where the road off the Javadi hills meets the plain, was long the seat of the Arani Jagir, the Maratha-era zamindari estate in the Carnatic whose palace patronage gave its weaver streets continuity through centuries of changing regional powers, and is known for thousands of household kuzhi thari pit looms in the front rooms of Padmasaliyar and Devanga weaver streets, warping bouts walked out along the lanes at dawn, dyeing and degumming yards on the river sand wells, zari and silk yarn depots, weavers co-operative societies and a Big Bazaar Street wholesale silk market producing the lighter affordable 380 to 600 gram GI-tagged saree for the everyday wardrobe rather than the heavyweight bridal trade?",
        "expected_slugs": [
            "place-arani-ancient-tondainadu-silk-weaving-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Handloom Silk Saree Weaving, Zari Warp & Korvai Interlocking")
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
