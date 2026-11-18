#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Coconut Shell Charcoal Siraattai Kari & High-Heat Goldsmithing Metallurgy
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
        "id": "SKR-01",
        "title": "Mature Endocarp Only, the Downward-Starved Earth Pit Read by Smoke Colour, Vaigai Water Quenching Instead of Earth Smothering & Ring-Testing into Kattai, Nurukku and Thool",
        "query": "How does the Madurai South Avani Moola street goldsmithing trade begin at the fuel pit rather than at the crucible, with siraattai kari manufactured and graded as a metallurgical fuel in its own right instead of gathered as firewood, using only the endocarp of fully mature thenga from the Vaigai grove belt split in halves, sun-dried under ten percent moisture and scraped free of husk fibre and brown testa because any fibre carried into the pit raises the ash, stacked shell-down in a shallow earth pit of one and a quarter to one and a half metres across and sixty centimetres deep and lit from the top so the carbonization front travels downward against the draught and is starved rather than fanned, the burner progressively sealing the rim with a wet earth and ash blanket and reading the four hundred to five hundred degree pyrolysis window purely by smoke colour as dense blue smoke thins into a clear shimmering haze, and then the distinguishing step of dousing the whole pit with Vaigai water from leather buckets and never smothering it under earth, because smothering leaves tar-rich soft brown ends and bakes grit into the lumps while quenching arrests ashing and freezes fixed carbon at seventy-five to eighty percent, before the drenched kari is spread two days on a mat terrace and then graded by ringing every lump by ear on a granite slab so a metallic ring passes and a dull thud goes back to the next pit, the sound stock screened over three bamboo sieves into kattai bench lumps of twenty to forty millimetres, nurukku crucible packing of five to twenty and thool powder under five at a yield of twenty-eight to thirty-two percent of shell weight?",
        "expected_slugs": [
            "technology-dense-coconut-endocarp-pyrolysis-and-low-ash-charcoal-quenching"
        ]
    },
    {
        "id": "SKR-02",
        "title": "A Static Siraattai Bed Worked by Human Lungs Through a Tapered Brass Pithalai Pipe, Three Flame Zones with a Nested Moosai, Charcoal-Bed Granulation and the Seamless 889°C Eutectic Fusion",
        "query": "Which Madurai bench stage is a static bed of graded siraattai kari and a pair of human lungs rather than a bellows-blast furnace, where a shallow clay-lined tray is packed with kattai lumps and nurukku chips, lit from a coal, and worked thereafter only through a tapered brass pithalai blowpipe with the smith holding air in his cheeks so he can keep an unbroken jet going while breathing in through his nose, deliberately working the ragged luminous reducing envelope, the short pale blue neutral cone whose tip runs near twelve hundred degrees Celsius and the oxidizing outer fringe, seating the gold moosai in a nest of nurukku so a charge of thirty to eighty grammes is heated mostly by radiation from the glowing bed while the cone only tips it and a float of thool charcoal powder with a pinch of venkaaram borax holds a carbon monoxide blanket over the metal so no cuprous oxide skin forms and the colour comes up clean, and where granulation is a charcoal-bed operation rather than a droplet cast into water because filings are laid in alternating beds of thool powder inside a closed crucible and taken just past the thousand and sixty-four degree melting point so the powder holds each droplet apart and it balls up in place by surface tension into granules of three tenths to eight tenths of a millimetre before the whole mass is washed out of the charcoal, those granules then set on the sheet with a thin paste of flour and copper salt and joined by walking the neutral cone across the work so the copper reduces to metal in the monoxide atmosphere and forms a gold copper eutectic at eight hundred and eighty-nine degrees well below the sheet, giving a fusion joint with no visible solder seam before forging, raising and annealing cycles on the granite pattadai?",
        "expected_slugs": [
            "technology-charcoal-bed-crucible-blowpipe-smelting-and-micro-granulation-soldering"
        ]
    },
    {
        "id": "SKR-03",
        "title": "The Three Pit Grades as Ring-Hard Stock at 0.55-0.70 g/cc with a Conchoidal Fracture, the Graphite-Struck Vaigai Clay Moosai Gold Will Not Wet & Siraattai Ash Beds Chosen Over Bone Cupels",
        "query": "What consumable stock sits in a South Avani Moola street thattar store, marked off from a founder's yard by containing no casting moulds at all, comprising the fuel sold in its three pit grades of kattai bench lumps of twenty to forty millimetres, nurukku crucible packing of five to twenty and thool powder under five, all of them ring-hard at an apparent density of fifty-five to seventy hundredths of a gramme per cubic centimetre against the twenty-five to thirty-five of wood charcoal and all breaking with a glossy black conchoidal fracture rather than the fibrous splintering face of a wood coal, together with the moosai crucibles thrown from Vaigai blue clay cut about evenly with a grog of ground spent crucibles and rice husk ash at forty to a hundred and twenty millilitres capacity with walls of eight to twelve millimetres, slow-fired and rubbed inside with a slurry of thool charcoal and rice gruel so a graphitic carbon film strikes on the first firing that molten gold will not wet, letting a whole button lift out clean with no metal lost to the wall, each with a loose lid and a lifting pip and a lipped pouring moosai kept aside for rods, and the shallow parting beds pressed from sieved siraattai ash bound with a little clay in a wooden former and chosen over bone ash deliberately because siraattai ash is high in potash and silica, takes up the litharge of a lead parting readily and does not drink the gold the way a soft bone cupel will, alongside a stone bar mould, a sweep-box for bench sweepings and a tray of spent crucibles waiting to be ground back into grog?",
        "expected_slugs": [
            "artifact-purified-low-ash-siraattai-charcoal-briquettes-and-refractory-clay-crucibles"
        ]
    },
    {
        "id": "SKR-04",
        "title": "A Drawn Brass Pipe Bent 15-20° in the Last 80 mm Instead of an Assayer's Clay Tube, Three Patterns of Doubled-Rod Idukki, the Sand-Bedded Dead-Rung Charnockite Pattadai & Manjadi Seed Weights",
        "query": "Which small kit of hard plant is bought in from four other crafts for a Madurai bench, its signature piece a drawn brass blowpipe rather than the clay tube of an assayer's hearth, the pipe four hundred and fifty to six hundred millimetres long with the bore tapering from about eight millimetres at the mouthpiece to one and two tenths to one and eight tenths at the nozzle and the last eighty millimetres set over at fifteen to twenty degrees so the smith can sight along his work while blowing, brass chosen over clay because it can be re-drawn when the orifice burns open, a dent can be worked out and the metal carries heat away from the lip, with a second finer pipe of about one millimetre kept for granule work alone, together with spring tongs or idukki forged from a single rod doubled back on itself so the limbs hold themselves open in three patterns, flat-jawed for sheet, box-jawed for wire and hollow-nosed for lifting a hot moosai, and the pattadai, a block of Madurai charnockite about three hundred by two hundred and fifty by two hundred millimetres bedded down in a sand box so that it rings dead because a ringing anvil marks and stretches thin gold sheet, its face carrying shallow dressed stakes and a lead-filled hollow for repousse, alongside a velvety black basanite uraikkal with its graded needle set, a bowl of beeswax and brick-dust chasing pitch, small brass hand-scales with manjadi seed weights of about twelve hundredths of a gramme, bone and agate burnishers, hair-fine iron drawplates and bamboo-handled files, and with no coin dies, no die punches and no sledgehammers in the kit at all?",
        "expected_slugs": [
            "artifact-tapered-brass-blowpipes-iron-tongs-and-granite-thattar-anvil-blocks"
        ]
    },
    {
        "id": "SKR-05",
        "title": "Carbon Per Unit of Bed Volume from a Glassy Isotropic Sclerenchyma Skeleton, Ash Under 1.5 Percent with No Slag Glaze, Sulfur Under 0.05 Percent Greying Silver & Boudouard Self-Reduction",
        "query": "Why will a goldsmith pay for coconut shell charcoal when firewood coal is cheaper, as a question of carbon per unit of bed volume, of mineral matter and above all of sulfur rather than of heat alone, given that the coconut endocarp is a sclerenchymatous shell of thirty to thirty-six percent lignin against the twenty to twenty-five of timber with no vessels, rays or growth rings so the carbon skeleton surviving pyrolysis is a continuous isotropic glassy network rather than a bundle of collapsed tubes, giving an apparent density of fifty-five to seventy hundredths of a gramme per cubic centimetre against twenty-five to thirty-five for wood charcoal which is near twice the carbon in the same handful of bed and is precisely what lets a static unblown bed hold its heat under nothing but lung pressure, where mineral matter of half to one and a half percent against three to eight for wood with almost no silica phytoliths or calcium oxalate means no fusible slag crust glazes over the lumps to blanket the bed and no grit beds itself into soft gold, where the decisive property is sulfur under five hundredths of a percent because at red heat sulfur attacks silver in preference to gold and leaves argentite films that grey the colour of an alloy and embrittle a fusion seam while gold work is sold on colour, and where combustion follows the Boudouard equilibrium so that above about nine hundred degrees carbon dioxide and carbon give two of carbon monoxide making a deep static bed self-reducing with its surface flame the fuel-rich envelope the bench wants, the blowpipe only driving a thin jet through it to raise a short pale neutral cone near twelve hundred degrees Celsius as working headroom over gold at one thousand and sixty-four and silver at nine hundred and sixty-one and deliberately far below an iron furnace so no ore reduction and no carburization is sought or possible, at a calorific value of twenty-nine to thirty-one megajoules a kilogramme with the glowing bed doing most of the heating by radiation?",
        "expected_slugs": [
            "concept-fixed-carbon-density-low-sulfur-metallurgical-combustion-and-flame-temperature"
        ]
    },
    {
        "id": "SKR-06",
        "title": "Three Things Inside One Cart Day at lat 9.9200 lng 78.1200: Copra-Grade Mature Nuts off the Vaigai Terraces, Shell Arriving as a Discarded By-Product & the Veli Street Fuel-and-Flame Quarter",
        "query": "What material terroir lets a charcoal-fuelled fine gold trade settle at latitude 9.9200 north and longitude 78.1200 east, where three things fall inside one cart day of each other, a steady surplus of thick-shelled mature coconut, a metropolitan appetite for fine work rather than bulk metal and a street dense enough for the two to meet, where the Vaigai lays sandy loam terraces through Othakadai, Sholavandan, Vadipatti, Thiruvedagam and Melur and the thenga grown on them is left to full maturity for copra rather than cut tender for drinking water because only a fully mature nut carries the three to five millimetre completely lignified endocarp worth carbonizing while a tender shell is thin and burns to friable kari, where the decisive economics is that the shell arrives as a by-product and not as a crop since the copra yards and oil mills crack and discard it so the fuel costs only carting and pit labour, a structure no inland hardwood-charcoal hearth could ever match and the reason a fuel-hungry craft is affordable in a city with no forest and no ore, where demand is equally particular in being temple and household rather than royal bullion, the thiruvabharanam of the Meenakshi Sundareswarar and Koodal Azhagar temples, the ornament commissions of the Chithirai Thiruvizha and the everyday gold of a market city all judged on colour and fineness of work, and where the binding ecology is the Veli street grid of the old city with the thattar bench cottages concentrated along South Avani Moola street and charcoal godowns, assay mandis, oil mills and bench workshops standing within a few hundred metres of one another in a marutham urban quarter organised around fuel and flame rather than around a mint?",
        "expected_slugs": [
            "concept-madurai-vaigai-riverine-coconut-groves-and-temple-metropolitan-goldsmithing-terroir"
        ]
    },
    {
        "id": "SKR-07",
        "title": "A Charcoal Bench as a Night Craft Lit with the Allangadi, the Sweep-Box and Thattan Thool as the Apprentice's Portion, Lead and Iron Barred from the Bench & Sethaaram Before Three Elders",
        "query": "What body of custom tells a South Avani Moola street smith what may be done and when, turning on the plain physical fact that a charcoal bench is a night craft, where Maduraikkanji sets out the two markets of the Pandya capital, the nalangadi that trades by day and the allangadi that opens at dusk, and the thattar benches belong to the second because a smith reads his neutral cone, the first dull red of an annealing and the colour coming up on a melt entirely by eye and none of those can be judged against daylight so the lamps and charcoal glow of the goldsmiths quarter are lit when the allangadi lights up, where shed custom follows the fire and the metal so the bed is laid and lit before the day's gold is weighed out, the first lump of a new pit's kari is set on the hearth edge for Viswakarma, and the bench is never swept into the street but into a sweep-box since the sweepings carry gold dust and the year's accumulation of thattan thool is burnt and panned as the apprentice's portion, where a man does not blow into the flame straight after eating or with a stained lip and lead, tin and iron filings are barred from the bench entirely because a trace of any of them will make gold short and crumbling under the hammer, where the assay lore is stricter still so a customer's metal is weighed in before the smith's hand touches it and weighed out against an agreed sethaaram wastage allowance while a dispute over maattu fineness goes to the guild panchayat with a touchstone streak witnessed by three elders, and where behind all of it stands the quarter's own cautionary charter, the Silappadikaram goldsmith who in the Kolaikkalan Kaathai lies to the Pandya king about the queen's anklet and has Kovalan killed, an episode the benches read not as tragedy but as the reason their assay discipline is public?",
        "expected_slugs": [
            "concept-sangam-maduraikkanji-night-bazaars-and-silappadikaram-goldsmith-quarter-lore"
        ]
    },
    {
        "id": "SKR-08",
        "title": "Madurai at lat 9.9200 lng 78.1200 as a Fuel Town Rather Than a Mint Quarter: South Avani Moola Street Bench Cottages, a Clay-Lined Charcoal Bed as the Defining Installation, No Bellows and No Ore",
        "query": "Which marutham metropolitan settlement at latitude 9.9200 north and longitude 78.1200 east on the Vaigai, the Pandya capital, is taken not as a mint quarter and not as the pon-sei-seri of royal bullion but as the hereditary seat of a bench craft whose defining input is siraattai kari, the graded charcoal burnt from mature coconut endocarp, its working ground South Avani Moola street inside the Veli grid around the Meenakshi Sundareswarar temple where one and two bench thattar cottages, charcoal godowns, oil mills and the guild assay mandi stand within a few hundred metres of each other and where the quarter lights its lamps at dusk with the allangadi because every judgement in the craft, the neutral cone, the first dull red and the colour rising on a melt, is made by eye in the dark, its one defining installation not a furnace at all but the shallow clay-lined charcoal bed worked by a tapered brass blowpipe and human lungs with no bellows, no blast and no ore anywhere in the quarter, its raw material gold brought in by customer and temple rather than mined and its fuel a by-product carted in from the copra yards of Othakadai, Sholavandan, Vadipatti and Melur and burnt in Vaigai bank pits at twenty-eight to thirty-two percent yield, its crucibles from street potters, its blowpipes from brass drawers, its tongs from blacksmiths and its granite pattadai from stone dressers, its market temple thiruvabharanam, Chithirai Thiruvizha commissions, household ornament and fine gold wire for zari, and its later history the story of that pit-charcoal chain being cut by liquefied gas and electric melting while the benches themselves survive?",
        "expected_slugs": [
            "place-madurai-ancient-pandya-thattar-goldsmith-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Coconut Shell Charcoal Siraattai Kari & High-Heat Goldsmithing Metallurgy")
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
