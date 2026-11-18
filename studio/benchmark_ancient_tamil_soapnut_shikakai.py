#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Soapnut Poovanthikottai & Shikakai Botanical Washing Chemistry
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
        "id": "PVN-01",
        "title": "Treading & Deseeding the Poovanthikottai Drupe, Nagagiri Sheet-Rock Solar Curing & Cold Thirumanimuthar Macerate",
        "query": "How do the drupe yards of the Tiruchengode and Sankari granitic hillocks turn a raw poovanthikottai berry of Sapindus emarginatus into a storable Kongu-Nadu surfactant: forest-floor drupes swept up at the leafless Margazhi to Panguni fruiting peak are trodden barefoot in shallow sheet-rock depressions rather than pounded, the single hard black globose seed is thumbed out as inert ballast carrying a rancidity-prone fixed oil and thrown back to the nursery heap, and only the amber pericarp shell is kept because the shell alone carries the whole ten to eleven and a half percent hederagenin sapindoside load; the deseeded shells are then raked one layer thick across the sun-struck granite drying yards of the Nagagiri foothills for three to five days until moisture falls from fifty-five percent to a leathery ten to twelve percent and water activity drops below 0.6 past the mould threshold, after which one measure of hand-broken pericarp is steeped overnight cold and never boiled in ten measures of hard Thirumanimuthar well water and kneaded until the pot throws a dense standing head of foam?",
        "expected_slugs": [
            "technology-soapnut-pericarp-deseeding-sun-drying-and-saponin-extraction"
        ]
    },
    {
        "id": "PVN-02",
        "title": "Sixty-to-Eighty Degree Vaanali Par-Roast, Weighed Vendhayam Galactomannan Blend & Kal-Chakku Silk-Sieve Grading",
        "query": "Which dry-milling trade of the Tiruchengode and Sankari powder sheds converts leathery Acacia concinna pods off the Kongu scrub into a free-flowing compounded bath powder by par-roasting and never cooking them, turning the pods continuously on a shallow cast-iron vaanali held between sixty and eighty degrees until moisture drops under eight percent so the pod stops bending and fractures cleanly while the same low roast kills pod-borer larvae and the staling lipases, keeping the fire down hard because past about a hundred and twenty degrees the glycosidic bond of the pod saponin hydrolyses and the powder darkens to a foam-dead brown sold off only as scouring grit, then charging the hand kal-chakku stone mill with a weighed blend of ten parts roasted pod, four parts cured poovanthikottai pericarp, two parts vendhayam fenugreek whose galactomannan mucilage restores the comb-slip the saponins strip, one part semparuthi leaf and one part kadukkai myrobalan, and sieving the mass through stretched silk cloth at sixty to eighty mesh while keeping the thirty-mesh tailings back as the brass abrasive fraction?",
        "expected_slugs": [
            "technology-shikakai-pod-roasting-herbal-powder-pulverization-and-oil-bath-scrub"
        ]
    },
    {
        "id": "PVN-03",
        "title": "Poovanthi Sattru Struck in the Ural, Padi-Measured Palm-Leaf Powder Cones & the Three-Agent Kongu Brass Paste",
        "query": "Which finished washing goods leave a Tiruchengode or Sankari household and the Kongu-Nadu botanical mandi, all of them struck in the wooden ural with the ulakkai pestle rather than smeared on a flat ammi slab: first poovanthi sattru, the twice-pounded soapnut concoction of cured pericarp bruised with a splash of water into a viscous straw-coloured liquor measured out in azhakku and padi at a weak one-in-twelve for silk, a standard one-in-ten for oiled hair and a strong one-in-five for ritual bronzes; second the sieved compounded shikakai bath powder folded into palm-leaf cones of a single bath's weight, sold by the padi at the weekly santhai and graded wholly by eye on colour, a pale biscuit powder fetching twice the browned one; and third the three-agent Kongu brass paste of pounded soapnut pericarp, sour tamarind pulp, sieved paddy-husk ash and a pinch of Sankari red earth, in which the saponin emulsifies burnt ghee, the tartaric acid strips cupric tarnish and the amorphous silica with the ferruginous clay gives a fine non-scoring abrasive?",
        "expected_slugs": [
            "artifact-stone-mortar-ground-poovanthikottai-and-fragrant-shikakai-culinary-cleaners"
        ]
    },
    {
        "id": "PVN-04",
        "title": "The Untinned Brass Vadikatti, the Mineral-Free Coir Thumbu Coil & the Evaporatively Cooled Unglazed Steeping Chatti",
        "query": "What hardware fills a Kongu-Nadu washing corner at Tiruchengode, three objects each answering a specific physical problem that a botanical surfactant creates: the perforated brass vadikatti strainer, a shallow spun dish of thirty to sixty fine punched holes with a riveted tang handle through which every pot of liquor is passed because a cold macerate carries shredded pericarp fibre and pod husk that mats into oiled hair and plugs a drain, and whose interior is deliberately left untinned because the mildly acidic extract near pH four and a half to five and a half slowly lifts a tin wash; the thumbu, a tight fist-sized coil of retted coconut husk bound with its own fibre, chosen over river sand and potsherd because coir carries no mineral phase at all and so shears a carbonised film off a brass wall by fibre stiffness without scoring the soft alloy; and the wide-mouthed low-bellied unglazed earthenware chatti whose porous sweating wall evaporatively cools the overnight steep several degrees below ambient, holding the liquor under the temperature at which the saponin glycoside begins to hydrolyse and the foam head falls?",
        "expected_slugs": [
            "artifact-perforated-brass-cleansing-strainers-and-earthenware-foaming-pots"
        ]
    },
    {
        "id": "PVN-05",
        "title": "Non-Ionic Glycoside Heads, No Calcium Stearate Lime-Soap Scum in 300-600 ppm Water, No Krafft Point & Oil Roll-Up",
        "query": "Which colloid physics explains why a cold pot of Tiruchengode soapnut liquor washes better in hard Kongu well water than a bar of soap does, read as surfactant engineering rather than pharmacology: the hederagenin triterpene sapindosides of the pericarp are bulky non-ionic amphiphiles with a rigid pentacyclic hydrophobe and an uncharged sugar head that adsorb at the air-water interface per the Gibbs adsorption isotherm, dropping surface tension from seventy-two to roughly thirty-eight to forty-five millinewtons per metre and aggregating above a critical micelle concentration near six-tenths to one gram per litre into micelles of notably low aggregation number; because the head group is an uncharged glycoside and not a carboxylate the molecule cannot be precipitated by the calcium and magnesium of three-hundred-to-six-hundred-parts-per-million Namakkal and Salem groundwater so it leaves no grey calcium stearate lime-soap scum, and having no Krafft point to fall below but only a far-off cloud point it is correct rather than compromised to wash cold; grease then leaves by contact-angle roll-up, snap-off and micellar solubilisation, while the liquor's pH four and a half to five and a half keeps keratin out of alkaline cuticle swelling and the one real hazard stays the membranolytic haemolytic conjunctiva-irritant action?",
        "expected_slugs": [
            "concept-triterpenoid-saponin-micellar-cleansing-and-lipid-emulsification-physics"
        ]
    },
    {
        "id": "PVN-06",
        "title": "Charnockite Gneiss, the Nagagiri Inselberg, 750-830 mm Retreating Monsoon Scrub & Water Stress Concentrating Saponin",
        "query": "What is the terroir argument for why the poovanthi tree of Tiruchengode yields a stronger washing drupe than the same species grown on irrigated land: the Tiruchengode and Sankari country is charnockite and hornblende-biotite gneiss of the Peninsular shield weathering to a shallow gravelly red ferruginous loam lying directly over sheet rock, out of which the Nagagiri inselberg rises as a steep resistant monadnock while the Thirumanimuthar gathers the drainage north to the Cauvery; rainfall is a thin seven hundred and fifty to eight hundred and thirty millimetres falling mostly in the retreating north-east monsoon, which on free-draining soil gives a genuine southern dry deciduous thorn scrub of the Mullai register where Sapindus emarginatus stands as a scattered emergent in association with Albizia amara, Acacia species and Dodonaea; and the drupe trade's working rule is that water stress concentrates saponin, a hillock tree on two or three feet of gravel setting a small thick resinous high-saponin pericarp while a wet-land tree throws leaf and a plump thin-shelled fruit that foams poorly, the tree standing on field bunds, village commons and temple approaches rather than in groves and taking fifteen to twenty years to full bearing?",
        "expected_slugs": [
            "concept-tiruchengode-granitic-dry-deciduous-scrub-and-sapindus-emarginatus-terroir"
        ]
    },
    {
        "id": "PVN-07",
        "title": "Friday Ennei-Aattal for the Women, the One-Naazhigai Wait Before the Paste & Oil as Carrier Not Victim of the Saponin",
        "query": "How is the Tamil oil-and-saponin wash ordered socially and calendrically in Kongu-Nadu, where the cleanser is inseparable from the oil it was designed to remove: the ennei-aattal is fixed to the week with Friday for the women of the house and Tuesday or Saturday for the men, never on the day of a death-rite or a fast and never twice in a week on a child, and the sequence is invariant for chemical reasons, warmed nallennai gingelly oil being worked into the crown and down the body and then left to stand about one naazhigai so it penetrates and lifts the day's dust, sweat salt and old sebum up into itself before the shikakai or poovanthikottai paste is worked in and takes oil and soil away in one operation, the saponin emulsifying rather than saponifying so that enough of the film survives for the skin to finish supple instead of stripped; around this the household orders who anoints whom first, runs the wash water out to the backyard murungai and coconut rather than the street, and ends the day in the kitchen, while the Sangam court registers keep the same grammar in the bathing and anointing of kings and bards before audience, the neeraattu festival bath and the gift of oil and cloth as paricil?",
        "expected_slugs": [
            "concept-sangam-ennei-aattal-sesame-oil-anointing-and-shikakai-ablution-rituals"
        ]
    },
    {
        "id": "PVN-08",
        "title": "Tiruchengode at 11.3800 / 77.8900, the Nagagiri Serpent Hill of Ardhanareeswarar & the Three-Fold Saponin Coincidence",
        "query": "Which hill town of the botanical wash lies at lat 11.3800 lng 77.8900 in Namakkal district of old Kongu-Nadu in the Mullai dry-scrub register, where the red gravel plain breaks against the steep gneissic monadnock of Nagagiri the serpent hill, climbed by a long flight of rock-cut steps to the Ardhanareeswarar sanctum and the Chengottu Velavar shrine, its drainage running north by the Thirumanimuthar to the Cauvery with Sankari fort and crossing east toward Salem, Erode west and Namakkal south, so that it sat on the hill road where the scrub country meets the plain and was a market before it was anything else; and in which three conditions coincide as they rarely do together, granitic water-stressed thorn scrub growing a thick-shelled high-saponin poovanthikottai drupe, a hard groundwater of three hundred to six hundred parts per million against which a non-ionic saponin outperforms any soap, and a weekly market with a commission mandi able to grade, bulk and forward cured pericarp, out of which came the Nagagiri foothill drying yards, the kal-chakku powder sheds and the saponin-haven reputation of the Kongu country?",
        "expected_slugs": [
            "place-tiruchengode-ancient-kongunadu-soapnut-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Soapnut Poovanthikottai & Shikakai Botanical Washing Chemistry")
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
