#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Dry Ginger Sukku Decoction, Panakam & Palm Jaggery Elixirs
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
        "id": "SKP-01",
        "title": "Dry Ginger Rhizome Alkaline Peeling, Coarse Stone Crushing & Controlled Water Decoction Simmering",
        "query": "How do the Valliyur and Nanguneri brewers turn stone-hard sukku into sukku kudineer, the hot dry ginger decoction drunk beside the cold karuppatti panakam: rubbing the chalk-coated rhizome in a slaked limestone chunnambu wash with a coir wad so the alkali lifts only the last papery skin and the clinging grit without a blade cutting into the oleoresin cortex, bouncing the heavy granite kuzhavi in a short vertical lift inside the stone ural so the brittle sukku cracks into coarse pea-sized grit instead of flour that would cloud the liquor and block the muslin, then simmering that grit in a measured three-to-one water charge in a clay pot over an ember fire held at a shiver just under a rolling boil and never covered tight until the liquor reduces by two thirds to one part, so the water-soluble shogaol passes into the kudineer while the volatile zingiberene aroma is not driven off, and straining the decoction hot onto broken palm jaggery for the panakam service?",
        "expected_slugs": [
            "technology-sun-dried-sukku-limestone-peeling-crushing-and-decoction-brewing"
        ]
    },
    {
        "id": "SKP-02",
        "title": "Palm Karuppatti Dissolution, Pepper-Cardamom Clarification & Earthenware Panakam Maturation",
        "query": "Which Valliyur craft makes the cold panakam that is never cooked: shaving dark palmyra karuppatti cakes off the coconut-shell chirattai mould with a curved knife and dissolving the shavings in cold unboiled well water so the jaggery is never caramelised and its smoky palm volatiles survive, standing the slurry an hour so field grit, excess slaked lime from the boiling pans and palm fibre settle out as a dark sludge, decanting the clear liquor off the sediment and passing it through doubled fine muslin two or three times until it runs clear mahogany with no cloud, folding in the aromatics off the fire entirely with bruised green cardamom, a pinch of coarse-cracked pepper, sukku powder, a grain of edible pacha karpooram camphor, crushed tulsi and lime juice, and then maturing the drink two to six hours in a wide-bellied unglazed earthen panakam pitcher whose weeping porous wall evaporates and pulls it several degrees below air temperature, the finished panakam drunk the same day and never refrigerated or reheated?",
        "expected_slugs": [
            "technology-palm-karuppatti-cardamom-syrup-blending-and-panakam-cooling-infusion"
        ]
    },
    {
        "id": "SKP-03",
        "title": "Clay-Simmered Sukku Kashayam Decoctions, Cold Jaggery Panakam Nectars & Herbal Confections",
        "query": "What are the finished drinkable products of the Valliyur and Nanguneri courtyard where two opposite pots stand in the same corner of the kitchen: the hot clay-simmered sukku kashayam reduced to one third, a clear amber sharply pungent liquor poured over broken karuppatti in the tumbler and drunk at dawn on an empty stomach or after a heavy feast for wind and cold; the cold karuppatti panakam nectar, dark mahogany and perfectly clear, cardamom and cracked pepper scented, camphor-cooled and lime-sharpened, carried in wide-bellied earthen panakam pitchers and ladled free to pilgrims and carters at the roadside thanneer pandal; the sukku malli coriander-and-ginger brew of houses that keep no coffee and the thicker pepper-sukku kaapi given to nursing mothers for forty days; the thick almost black sukku-karuppatti lehyam taken by the spoon through the cold months; and the small pressed dried panakam cakes of karuppatti, sukku powder and cardamom broken into water on the road, none of which keep beyond the day?",
        "expected_slugs": [
            "artifact-stone-crushed-sukku-kashayam-concentrates-and-earthen-panakam-pitchers"
        ]
    },
    {
        "id": "SKP-04",
        "title": "Heavy Granite Sukku Crushers, Fine Muslin Kashayam Strainers & Bronze Boiling Urulis",
        "query": "What vessels and implements make up the Valliyur sukku kudineer and panakam toolkit, chosen against the two enemies of iron and fine powder: the deep narrow-mouthed granite ural mortar sunk into the courtyard floor so it cannot rock and its long heavy granite kuzhavi pestle bounced in a short vertical drop so its own weight cracks the brittle sukku into coarse grit, with a smaller hand kuzhavi and a flat ammi slab for bruising cardamom and pepper; squares of fine bleached muslin used single for the hot kashayam and doubled for clarifying the cold panakam liquor, tied over a split-bamboo hoop that sits on the pot mouth and boiled and sun-dried after every use; thick-walled bell metal and cast bronze kashayam urulis whose mass holds even ember heat without scorching and narrow-necked unglazed clay decoction pots reserved for decoction alone; the wide-bellied porous earthen panakam pitcher standing on wet sand with cloth tied over its mouth; coconut-shell chirattai and bamboo ladles kept always dry, palm-leaf and brass padi measures that set the three-to-one water charge, and a curved karuppatti shaving knife, with iron refused throughout because ginger and jaggery phenolics strike blue-black in iron?",
        "expected_slugs": [
            "artifact-heavy-granite-sukku-kuzhavi-crushers-and-bell-metal-kashayam-vessels"
        ]
    },
    {
        "id": "SKP-05",
        "title": "Gingerol to 6-Shogaol Thermal Conversion, Gastric Vasodilation & Anti-Flatulent Thermogenesis",
        "query": "Why does a tumbler of Valliyur sukku kudineer make the chest and belly go warm, and why must a cold karuppatti panakam stand beside it, read as a heat-transport problem in the gut wall rather than a question of taste: the acidic simmering pot finishing the dehydration of 6-gingerol to 6-shogaol whose greater lipophilicity lets it cross the mucus layer and enterocyte membrane and actually reach the TRPV1 vanilloid receptors on the sensory endings lining the gastric and duodenal mucosa, where receptor firing releases CGRP and substance P to produce reflex splanchnic vasodilation and a measurable rise in mucosal blood flow so that warm blood perfusing the gut wall is itself the felt warmth that Siddha names ushna veeriyam; the same signalling accelerating gastric emptying, shortening small-bowel transit and relaxing the lower oesophageal and pyloric sphincters so trapped gas is released, which is the carminative anti-flatulent action against vaayu given after a heavy feast; shogaol also raising sympathetic tone to brown adipose tissue and diet-induced thermogenesis and suppressing 5-HT3 nausea; and against all that heat the panakam supplying the opposing cold vector of karuppatti sugars, lime and tulsi acids, edible camphor and the real evaporative chill of the porous clay pitcher, so that hot kudineer and cold panakam are one prescription with two signs holding the body in thermal balance?",
        "expected_slugs": [
            "concept-gingerol-to-shogaol-thermal-dehydration-and-digestive-thermodynamics"
        ]
    },
    {
        "id": "SKP-06",
        "title": "Valliyur Red Sandy Loam Microclimate, Palmyrah Karuppatti Terroir & Mountain Ginger Synergy",
        "query": "Why did the Valliyur and Nanguneri plain of all the Tamil country become the bench for panakam and sukku kudineer: dry red sandy loam and gravelly ferruginous regolith weathered off the Mahendragiri and Kalakkad flank of the Western Ghats, low in organic carbon, fast-draining and hot at the surface, ground that will not carry a watery garden crop unirrigated but suits the drought-hardy palmyra Borassus flabellifer whose deep root finds the water table and whose rows line every field bund from Valliyur to Radhapuram, giving the dark smoky slightly salty karuppatti that the panakam wants where paler cane jaggery makes a flatter drink; a Mullai-Palai rain-shadow microclimate taking most of its rain from the reversed north-east monsoon with very little May rainfall and Chithirai and Vaikasi afternoons near forty degrees, whose low afternoon humidity is also what makes the porous earthen pitcher chill its contents efficiently; and the complementary upland supply where the plain is too hot for ginger so the high-fibre high-oleoresin rhizome comes down the Ghat passes from the Kalakkad, Papanasam and Courtallam hills to meet the plains palm sugar, making the tumbler two ecological zones deep in a vertical pairing of hill rhizome and plain palm?",
        "expected_slugs": [
            "concept-valliyur-nanguneri-dry-red-soil-plain-and-palmyra-jaggery-elixir-terroir"
        ]
    },
    {
        "id": "SKP-07",
        "title": "Sangam Panakam Thirst-Quenching Hospitality, Chithirai Summer Feasts & Siddha Vata-Kapha Balance",
        "query": "What is the cultural and pharmacological doctrine behind panakam, the only Tamil drink whose normal price is nothing: the ethic of virunthombal in which giving water is the charity with the lowest threshold and the highest merit, so that sweetened spiced panakam is water raised to hospitality and a jaggery drink ladled from an earthen pitcher at a roadside pandal counts as dharmam rather than refreshment, the keeper taking no coin and asking no caste and the ladle touching no lip; its place in the fiercest weeks of the ritual calendar at the Chithirai and Vaikasi temple car festivals, Panguni Uthiram, the Rama Navami panakam pandals, Tamil New Year and the Aadi pilgrimage roads when panakam, neer mor and nungu are poured out for whole walking crowds, the drink being offered to the deity first in the summer abhishekam and then distributed as prasadam; and the Siddha Chithirai kaalam seasonal regimen reading early summer as the time when accumulated Kapha or aiyam liquefies in rising heat while Vata rises with dehydration and salt loss, so the cold karuppatti sweetness pacifies Vata while the pepper, dry ginger sukku and cardamom folded in cut the loosened Kapha that a plain sweet cold drink would aggravate, the same pharmacology run backwards giving the hot sukku kudineer of the Margazhi and Thai winter?",
        "expected_slugs": [
            "concept-sangam-panakam-hospitality-feasts-and-siddha-seasonal-dosha-alleviation"
        ]
    },
    {
        "id": "SKP-08",
        "title": "Old Pandya Pass-Road Temple Town on the Mullai-Palai Dry Red Plains of Tirunelveli District",
        "query": "Which old Pandya pass-road town and temple settlement at lat 8.3800 lng 77.6100, in the Radhapuram and Nanguneri tracts of Tirunelveli district in the far south of Tamil Nadu, sits in Mullai-Palai dry red plains country below the Mahendragiri and Kalakkad flank of the Western Ghats where the land falls away east toward Tiruchendur and the Gulf of Mannar, a rain-shadowed plain of gravelly red sandy loam with palmyra-lined field bunds crossed by the ancient Pandya highway running from Madurai and Tirunelveli down to Nagercoil and the Kerala passes, long serving as the grading and transit point where hill-cured sukku, pepper and cardamom coming down the Ghat met plains palmyra karuppatti going up, famous for its Mariamman temple whose Chithirai and Aadi festival crowds walk in from every direction and are met by thanneer pandals ladling free panakam on each approach road, and whose bazaar courtyards still hold the sunken granite urals, the bell metal kashayam urulis and the wide-bellied earthen panakam pitchers of the dry ginger decoction and palm jaggery elixir craft?",
        "expected_slugs": [
            "place-valliyur-ancient-pandya-sukku-panakam-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Dry Ginger Sukku Decoction, Panakam & Palm Jaggery Elixirs")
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
