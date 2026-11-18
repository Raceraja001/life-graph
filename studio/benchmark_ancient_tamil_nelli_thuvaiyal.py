#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Gooseberry Salted Squash Nelli Thuvaiyal & Sun-Dried Podi Therapeutics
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
        "id": "NLT-01",
        "title": "Steamed Amla Deseeding, Stone Ammi-Kal Wet Grinding & Roasted Lentil Thuvaiyal Pounding",
        "query": "How do the Rajapalayam and Ayyanar Kovil foothill kitchens turn the small fibrous hill nelli into a same-day wet nelli thuvaiyal with no sugar, no honey, no syrup and no sealed crock anywhere in the process: setting the whole fruit in a perforated basket over the morning kanji pot and steam-softening it by avithal only until the six vertical ribs part and the segments slacken under light thumb pressure, never submerging it in boiling water so nothing sour runs out, then pressing the cooled segments open and flicking out the hard six-angled stone and its fibrous raft by thumb and forefinger as vidhai neekkam with no blade and no mill touching the seed, dry-roasting split ulutham paruppu and kadalai paruppu on a thick clay kal chatti with vara milagai, a lump of perungayam and a generous fistful of karuveppilai until the lentil skins blister and crack and the curry leaf goes brittle enough to crumble between the fingers, and then grinding that hot roasted base together with the steamed segments on the flat black granite ammi-kal slab under a two-handed rocking roller stroke that shears and smears rather than pounds, so the paste stays deliberately kal-kal coarse and grainy with lentil fragments and leaf flecks still visible, finished off the stone with coarse rock salt and a spoon of raw uncooked nallennai gingelly oil, no water added and nothing tempered or reheated?",
        "expected_slugs": [
            "technology-steamed-amla-stone-grinding-curry-leaf-blending-and-thuvaiyal-pounding"
        ]
    },
    {
        "id": "NLT-02",
        "title": "Shredded Amla Salt-Tossing, Aerobic Solar Dehydration & Spiced Digestive Podi Pulverization",
        "query": "Which Rajapalayam craft is the long-keeping dry counterpart of the same-day wet relish, a salt-and-sun process carrying no sugar, no jaggery syrup, no honey and no sealed or buried vessel at any stage: rubbing the deseeded Ayyanar Kovil foothill fruit against a coconut-shell thuruvi scraper into short curled ribbons a thumbnail long rather than cutting it in halves, because a ribbon dries through evenly in three days where a halved fruit takes a week and sours in the middle, tossing the shreds in coarse rock salt in a wide bronze pan and leaving them about an hour so osmosis pulls a sharp sour brine out that is poured off and never returned since it carries the free water that would feed spoilage, spreading the drained shreds one layer deep on panai olai palm-leaf mats raised on stones so air moves underneath as well as over with trays never stacked, turning them by hand twice a day through three to five days of open Chithirai and Vaikasi sun and carrying every mat indoors before dusk against the cold Ghat-gap night mist and heavy dew so that nothing ever goes anaerobic and no fermentation or mould starts, drying until the leathery amber flake rattles on the mat at a fifth of the green weight, and then dry-roasting those flakes a second time with milagu, seeragam, vendhayam and sukku and pulverizing them into a fine grey-green powder sifted through a brass sallada and stored loose in a wide-mouthed jar with cloth tied over the mouth, never corked and never luted so the powder can breathe off stray moisture?",
        "expected_slugs": [
            "technology-sun-cured-nellikai-shred-dehydration-and-medicinal-podi-pulverization"
        ]
    },
    {
        "id": "NLT-03",
        "title": "Freshly Pounded Wet Nelli Thuvaiyal Pastes, Sun-Dried Amla Flakes & Long-Keeping Podis",
        "query": "What are the finished eaten products of the Rajapalayam foothill nelli relish craft, one fruit with two shelf-lives and not a single sweet or confection among them: the coarse kal-kal wet thuvaiyal, a dull olive-grey grainy scoopable mass of ground steamed segments, roasted ulutham and kadalai paruppu, blistered curry leaf and asafoetida bound with raw gingelly oil, mounded beside hot rice at noon with a spoon of oil poured over or eaten at night with kanji and finished the same day because by next morning the oil separates and the paste turns flat and watery; the fiery milagu nelli thuvaiyal of the height of the gathering season with cracked black pepper replacing most of the chilli, and the thin dark karuveppilai-heavy version with far more curry leaf than fruit given to nursing mothers and to anyone off their food; the leathery amber curled salted nelli vathal flake eaten straight out of the jar as a sour chew by cart drivers and walkers, crisped briefly in oil as a side for rice or dropped into kanji and rasam to sour them when tamarind is short; the fine grey-green sour-pungent nelli podi mixed by the spoon into the first mouthful of hot rice with gingelly oil or stirred into warm water as a digestive after a heavy feast; and the hard pressed nelli kal uppu cakes of pounded flake, rock salt and pepper broken off and sucked on a long march against thirst and bleeding gums, so that the paste is food, the podi is medicine eaten as food and the cake is ration, none of them syruped and none kept in a luted or buried pot?",
        "expected_slugs": [
            "artifact-fresh-ground-coarse-nelli-thuvaiyal-pastes-and-sun-dried-amla-digestive-powders"
        ]
    },
    {
        "id": "NLT-04",
        "title": "Black Granite Ammi-Kuzhavi Grinding Slabs, Palm Leaf Flaking Mats & Brass Sifting Sieves",
        "query": "What vessels and implements make up the Rajapalayam nelli thuvaiyal and podi household toolkit, a kit organised around shearing on a flat stone rather than pounding in a deep mortar and around one absolute prohibition on iron: the low rectangular black granite ammi-kal slab about two feet by one, bedded in a mud plinth at squatting height in the kitchen corner and slightly tilted so liquor runs back to the grinder, its working face kept deliberately rough by a stone-dresser who comes every few years to re-pit it with a chisel because a polished ammi slips and will not break roasted gram, and its long heavy cylindrical kuzhavi roller held at both ends and rocked across the slab so the paste is smeared and sheared coarse instead of pounded to slurry, with a small separate ammi kept for pepper and cumin alone; the coconut-shell chirattai thuruvi scraper with its punched and burred shredding lip clamped to a low wooden bench; the panai olai palm-leaf flaking mats always raised on stones and loaded one layer deep and carried indoors each evening before the Ghat mist, sun-scalded and brushed between batches and never washed with soap; the thick clay kal chatti reserved only for dry-roasting lentils, chilli and spice and never used for anything wet; graded coarse and fine brass pithalai sallada sieves for grading the pulverized podi; wide-mouthed stoneware and glazed clay jars closed with tied cloth rather than cork or mud lute so the contents breathe; moringa-stem ladles, coconut-shell measures and a bronze salt-tossing pan; and a refusal of all iron blades, iron salting vessels and tin drying trays because gooseberry gallotannins strike an inky blue-black with ferric iron and turn the paste the colour of soot?",
        "expected_slugs": [
            "artifact-black-granite-ammi-kuzhavi-slabs-and-woven-bamboo-flaking-sieves"
        ]
    },
    {
        "id": "NLT-05",
        "title": "Tannin-Ascorbate Polyphenol Synergy, Salivary Secretion Induction & Lipid Oxidation Inhibition",
        "query": "Why does the mouth flood before the first swallow of a Rajapalayam nelli thuvaiyal, and why does a raw oil-bound uncooked paste not go rancid by evening, read as a problem in secretion and in oil rancidity rather than in nutrition: the relish being steamed for minutes and never boiled and ground cold on stone with no syrup boiling and no candying stage, so the ascorbate never takes a long thermal load while the gallotannin fraction acts as a sacrificial reducing partner holding it reduced inside a savoury salt-and-oil matrix instead of a sugar one, with rock salt dropping the water activity and raw gingelly oil capping the surface so the aqueous phase enzymes need is simply unavailable; the rare simultaneity of strong sourness and strong astringency on the tongue recruiting the chorda tympani and glossopharyngeal afferents together, the efferent arc through the otic and submandibular ganglia raising parotid and submandibular flow sharply and carrying salivary amylase and bicarbonate forward before the first mouthful of rice is swallowed, so starch digestion is primed and the bolus buffered in advance, which is the agni thoonduthal appetite-kindling that explains why a thuvaiyal is set out at the beginning of the meal and the podi mixed into the first handful of rice rather than served at the end like a sweet, the astringency also contracting and tightening the gum and buccal mucosa; and the same gallotannins acting as chain-breaking hydrogen donors that intercept peroxyl radicals in the propagation step, quench hydroxyl radicals and chelate the trace metals that catalyse initiation, showing up measurably as suppressed malondialdehyde and depressed peroxide value in the uncooked oil phase, which is the laboratory form of the kitchen statement that the oil does not turn, and which is also why ferric iron is banned since it both catalyses the peroxidation the tannins exist to stop and complexes them into an inky black?",
        "expected_slugs": [
            "concept-tannin-ascorbate-complexation-lipid-peroxidation-inhibition-and-digestive-salivation"
        ]
    },
    {
        "id": "NLT-06",
        "title": "Rajapalayam Ayyanar Kovil Foothill Gravel Loams, Mountain Stream Mist & Wild Emblica Terroir",
        "query": "Why did the Rajapalayam foothills become a country of ground relish and salted powder rather than a country of preserves, answered from the stones underfoot and the hour after dusk: a colluvial apron of coarse quartzo-feldspathic gneiss shingle, boulder wash and gravel loam kooza-kal mann carried down by the hill streams below the Sanjeevi hills and the Ayyanar Kovil falls on the Virudhunagar flank of the Western Ghats, ground so stony and so fast-draining that no irrigated fruit crop will hold on it while the self-sown wild gooseberry of the Shenbagathoppu and Srivilliputhur sanctuary-margin scrub grows untended on the bunds and sets fruit that is small, dense, thick-skinned, deeply six-ribbed and markedly fibrous around the stone with a very high tannin load, nothing like a big soft watery garden fruit; a double-sided Kurinji-Mullai boundary microclimate where Chithirai and Vaikasi afternoons run near forty degrees with low humidity giving ideal flat drying weather, yet the Ayyanar Kovil stream mist and the cold air pouring out of the Ghat gap behind the town come down onto the plain within an hour of dusk with heavy dew, so that the two facts together dictate the craft's exact drying rule of spreading one layer deep and drying hard for three days with every mat taken indoors before dark where a town with dry nights could leave the trays out; and the decisive consequence that fruit this fibrous cannot be candied whole because the fibre raft around the stone stays stringy however long it cooks and fruit this astringent cannot be eaten raw in quantity, so the local answer was to steam it, thumb out the stone and grind it coarse on stone with roasted lentils and oil, or to shred, salt and sun-dry it, the terroir giving this town a relish and a powder rather than a confection, with the whole craft running on the Chithirai headload gathering because nothing here is planted?",
        "expected_slugs": [
            "concept-rajapalayam-western-ghats-ayyanar-kovil-foothill-alluvium-and-wild-amla-terroir"
        ]
    },
    {
        "id": "NLT-07",
        "title": "Sangam Warrior Travel Rations, Thuvaiyal Shelf-Life Longevity & Classical Anti-Scurvy Lore",
        "query": "What is the doctrine of nelli relish as marching food rather than as a courtly rejuvenative elixir, the gooseberry read in the Rajapalayam foothills as the thing you carry: pothi soru and kattu soru, cold rice packed into a banana or palm leaf with a lump of thick relish pressed into the middle and the leaf knotted shut, the ration of the padaiveeran on the march, of the carter on the Pandya pass roads running west toward Shenkottai and Achankovil and of the pilgrim walking up to the Ghat shrines, nelli thuvaiyal being almost the perfect filling because it has no curd, no coconut milk and no dairy of any kind, almost no free water, high salt and a raw oil coat, so where a yoghurt or vegetable curry in the same bundle sours by afternoon the gooseberry paste comes through a day and a night of heat unchanged while the vathal flake and hard salt cake ride in a fold of the waistcloth and travel better still; the cluster that classical Tamil medical writing describes in men long on the road or long in garrison of slack bleeding gums and loosening teeth, dry mouth, bruising and a heaviness no amount of rice fixes, prescribed against with a sour relish carried with the rice in the idiom of taste and dosha but amounting in effect to scurvy prevention, since a salted uncooked gooseberry paste and its sun-dried flake are among the few ascorbate-bearing foods that survive in a cloth bundle, which is why the sucking cake exists as a road medicine disguised as a snack; the two products mapping onto two journeys with the wet paste for the one-day trip and the vathal and podi for the march, cart haul and year of no fruit, the keeping agents stated plainly as uppu, veyil and ennai rather than sugar, smoke or a buried pot; and the household economics in which the podi jar is the cheapest standing insurance in the house, so the relish is the ration and garrison food of the dry Pandya borderlands?",
        "expected_slugs": [
            "concept-sangam-military-rations-travel-food-thuvaiyal-preservation-and-anti-scurvy-lore"
        ]
    },
    {
        "id": "NLT-08",
        "title": "Pandya Western Borderland Foothill Town on the Kurinji-Mullai Gravel Apron of Virudhunagar District",
        "query": "Which foothill town at lat 9.4500 lng 77.5500 in Virudhunagar district of far southern Tamil Nadu is the gooseberry-relish seat of the old Pandya western borderlands, standing on the Kurinji-Mullai boundary at the exact point where the Western Ghats wall breaks into a gap behind the Sanjeevi hills and the Ayyanar Kovil falls, a gap that lets hot plain air up by day and cold mist down by night and so governs the whole craft; a settlement set on a stony colluvial apron of gneiss shingle and gravel loam washed off the Ghat face, too stony for garden fruit and exactly right for self-sown scrub, watered by the Gundar and the short hill streams that run hard in the north-east monsoon and thin in the hot months; with the scrub and fringe forest of the Srivilliputhur grizzled giant squirrel sanctuary and Shenbagathoppu rising immediately behind it carrying wild Phyllanthus emblica whose small, dense, thick-skinned, fibrous fruit comes down in Chithirai head-loads to the bazaar picked and delivered the same morning; long a staging point on the Pandya pass road running west over Shenkottai and Achankovil toward the Kerala coast, walked by carters, soldiers and pilgrims carrying pothi soru with a lump of thuvaiyal in the middle; and still the town whose foothill kitchens and bazaar-street vaidyasalai cottages hold the squat black granite ammi-kal slabs bedded in mud plinths, the coconut-shell thuruvi scrapers on low benches, the panai olai drying mats raised on stones in every open yard through Chithirai, the brass sallada sieves and the cloth-mouthed podi jars, the place where the wild gooseberry is not candied but steamed, stone-ground and salted into the sun?",
        "expected_slugs": [
            "place-rajapalayam-ancient-pandya-nelli-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Gooseberry Salted Squash Nelli Thuvaiyal & Sun-Dried Podi Therapeutics")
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
