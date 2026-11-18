#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Country Lime Mortar Chunnam Surki Slaking & Temple Stucco Sudhai Sculpture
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
        "id": "CNM-01",
        "title": "Two Feedstocks at Two Temperatures Never Blended in the Kiln, the Moonru-Kan Continuous Draw Shaft, the Mulgu-Vadi-Pakkuva Pit Cascade & Pasaineer Instead of Fresh Jaggery Water",
        "query": "Which Avudaiyarkoil lime trade of the lower Vellar breaks with every lagoon shell-burning district in one decision, burning two feedstocks at two temperatures in two separate charges and never blending them inside the kiln but only afterwards in the grinding trough: matti and aatru-chippi valves dredged at Mimisal and Kattumavadi are held low and slow at seven hundred and eighty to eight hundred and fifty degrees for thirty-six to forty hours over panai-matta palmyra frond and velikaruvelam charcoal, stopped deliberately short of the nine hundred and fifty the lagoon kilns run, because a thin aragonite valve dead-burns far below the temperature at which a limestone would and sinters into grit that slakes sluggishly and pops out of a finished skin months later, while sukkan-kal calcrete nodules dug from the Aranthangi karisal are fired as a separate charge at nine hundred and fifty to a thousand over hardwood thundu-kari because an argillaceous nodule must reach incipient clinkering before its silica will combine into belite and give a hydraulic set; both charges go down the moonru-kan chunnak-kalam, a three-draw-eye continuous kiln charged at the crown and drawn from alternating basal eyes rather than batch-fired and cooled; slaking is then a cascade of three pits and not one, quicklime drowned in three parts water in the mulgu-kuzhi under a reed hurdle at seventy to ninety degrees and never sprinkled, the boiling milk run through a twenty-four-mesh nunnu-sallada bamboo sieve down a launder into the vadi-kuzhi which strands the kari-kal core residue and every unburnt grain, the step the lagoon districts omit and the reason this sudhai does not pit and pop, and the strained putty maturing in the pakkuva-kuzhi under a standing nee-moodi water blanket for three months for mortar and twelve to eighteen for sudhai; and whose gauging liquor is pasaineer, one padi of crushed kadukkai to two of panai-vellam in ten of water with a handful of vendhayam and a trace of kalli-pal, fermented twenty-one days for mortar and forty for sudhai, fresh jaggery water being refused outright because it is the ferment and not the sugar that yields the aldonic acids which retard and chelate?",
        "expected_slugs": [
            "technology-seashell-and-kankar-calcination-pit-slaking-and-jaggery-fermentation"
        ]
    },
    {
        "id": "CNM-02",
        "title": "Sixteen Radial Pattai Floor Segments and Tandem Off-Track Urundai-Kal Rollers, the Kai-Pidi Damp-Grinding Rule, a Bulking Coat Left Deliberately to Crack & the Pal-Pasai Erumai-Kombu Burnish",
        "query": "Which karai-chekku and four-coat sudhai system parts company with the single edge-runner and the three-coat stucco of the other Tamil lime districts on two mechanical points: the mill is a granite trough six and a half metres across and forty-five centimetres deep whose floor is paved in sixteen radial pattai segments bedded in lime so a worn segment lifts out without rebuilding the mill, and it carries two urundai-kal rollers in tandem on one vaagai-wood kadaippu-maram sweep, a leading roller of one and three tenths metres by thirty-five centimetres at about a thousand and fifty kilogrammes and a trailing roller of one metre by twenty-eight set off-track by fifteen centimetres so the pair sweeps two different radii and the batch is worked evenly instead of being rutted by one wheel, a pair of aattu-madu bullocks walking four to six hundred circuits over about three naazhigai per ten-padi batch while a boy follows with a thaduppu-palagai scraper board turning the ridge back under the roller; the governing rule being that mortar is ground damp and never wet, only enough pasaineer to pass the kai-pidi test of a ball that holds a thumbprint and does not weep, because a floating wet paste is sheared by nothing and never develops its fines; and over that the modelling, karadu-pootu a twelve to eighteen millimetre keying coat of one lime to three coarse surki and grit keyed with chopped panai-naar and sanal tow thrown hard at a raked overnight-soaked padhukkai stepped brick core, uruvu-pootu a ten to fifteen millimetre bulking coat over a fibre-wound sattam armature that establishes mass and posture and is then left three to seven days deliberately to crack because a coat that will shrink is made to shrink there, mel-pootu a six to ten millimetre modelling coat worked wet-on-firm with thumb and brass karandi at one figure-member a day so no cold joint crosses a face, and vennai-pootu a two to four millimetre butter skin of twelve-to-eighteen-month pakkuva-kuzhi putty with no sand at all let down with vaathu-muttai white, ilaneer and a trace of kalli-pal, then burnished at the pal-pasai stage with a vellai-palingu quartz pebble and an erumai-kombu buffalo-horn tool that reaches undercuts and drapery folds a pebble cannot, mineral earths laid into the damp skin and fourteen days of twice-daily panai-naar brush misting under wet cadjan shade?",
        "expected_slugs": [
            "technology-rotary-bullock-mortar-grinding-and-fine-sudhai-stucco-sculpting"
        ]
    },
    {
        "id": "CNM-03",
        "title": "A Joint Kept Weaker and Softer Than Its Own Chengal Brick on Purpose, Four-to-One Palingu-Chunnam Closed With a Duck-Egg Skin & the Icon as a Maintained Object Rather Than a Finished One",
        "query": "Which three products does the Avudaiyarkoil trough actually turn out, specified by use rather than by recipe and each defined by what it refuses: karai the bonding mortar at two parts matti shell chunnam to one part sukkan-kal lime to one part surki, gauged with twenty-one-day pasaineer and bedded into vimana basement courses, tank revetments and damp coursing, reaching only two to five megapascals at a year and six to ten after decades, the low figure being the design intent because the joint is deliberately kept weaker and softer than the chengal brick it beds so that movement is taken by the mortar and the brick is never the sacrificial member, since a joint stronger than its brick merely relocates the crack into the brick where it cannot be repointed; palingu-chunnam the polished wall plaster at four parts shell chunnam to one of fine surki in three coats to eighteen millimetres total, closed with a two-millimetre vaathu-muttai duck-egg-white skin and burnished to a glassy faintly translucent non-absorbent sheen that reads like marble, wipes clean, and is the only Tamil ground on which true fresco into the damp skin was ever possible; and the sudhai icons as the third product, brick-cored and armature-carried figures on gopuram tiers, kodungai cornices and nasi dormers typically nine tenths to two and four tenths metres tall whose dead weight is held to roughly a third of equivalent solid mass by the padhukkai stepped core, and whose real virtue is one stone does not have, that they are repairable and recoatable, so that a sudhai figure is a maintained object and never a finished one and reading it as a ruin that has been tampered with mistakes the entire medium; all three built on the same matured strained pakkuva-kuzhi putty and the same fermented liquor and differing only in aggregate and age, and all three still legible in the Atmanathaswamy gopuram tiers, the stucco of the Aranthangi and Pudukkottai tract and the lime-rendered faces of Thirumayam fort, where a conservator can tell the three specifications apart by eye in a single wall section?",
        "expected_slugs": [
            "artifact-fermented-lime-surki-bonding-mortars-and-fine-sculptural-sudhai-plasters"
        ]
    },
    {
        "id": "CNM-04",
        "title": "Ferric Gallate as the Reason the Trowels Are Brass, the Graded Agal-Mun-Kuchi Karandi Set, Tandem Roller Bore Wear Measured in Load-Years & the Padi Measures That Carry a Recipe Across Generations",
        "query": "Which Avudaiyarkoil toolkit is organised by one chemical argument, that no iron may be permitted to touch a tannin-gauged mortar, because a kadukkai-bearing paste worked with an iron trowel strikes ferric gallate, an iron-tannin blue-black stain that migrates into a white skin and goes on darkening for years long after the sthapathi has left, so that brass is a chemical choice and not a cheap substitute for steel, the laying and modelling tools being pithalai brass and the beating bats vaagai wood while iron is confined to the two places it can do no harm, the sattam armature which is buried and coated and the stone-dressing chisels which never meet wet lime: the graded brass set running from the agal-karandi, a broad hundred-and-eighty-millimetre laying leaf for the karadu and uruvu coats, through the ninety-millimetre pointed mun-karandi which is the tool the modelling coat is actually shaped with, to the thirty-five-millimetre cranked-neck kuchi-karandi for undercuts and drapery, alongside a pithalai thattu-thaduppu float; the heavy plant being the karai-chekku trough six and a half metres across floored in sixteen radial pattai segments, the tandem urundai-kal rollers at roughly a thousand and fifty and six hundred kilogrammes whose surviving bore wear beside temple tanks still measures a mill's working life in load-years, and the moonru-kan chunnak-kalam kiln shells now mostly stumps of mud-daubed brick with their three basal eyes legible; the pit line surviving as three chengal-brick-in-lime basins, mulgu, vadi and pakkuva, with the vadi-kuzhi launder and its twenty-four-mesh nunnu-sallada bamboo sieve; and the finishing and measuring tools being vellai-palingu quartz pebbles and erumai-kombu buffalo-horn burnishers warmed in the hand for folds a pebble cannot enter, panai-naar thurusu misting brushes, the padi and marakkal measures that hold the kalappu ratios fixed across a twelve-year campaign and across generations which is how a recipe survives without being written, the shaded mun-pandam ferment jars under cadjan lids, and the vaagai-wood thattu compaction bats, trowel and plumb bob worshipped at Ayudha Puja with the rest?",
        "expected_slugs": [
            "artifact-circular-granite-chekku-grinding-troughs-and-brass-carving-trowels"
        ]
    },
    {
        "id": "CNM-05",
        "title": "Why a Mortar Five Times Weaker Outlives One Five Times Stronger: a Blunted Crack Tip and a Process Zone, Work of Fracture Up an Order of Magnitude at Two-to-Seven Gigapascals, and the Cement Patch That Spalls What It Was Meant to Save",
        "query": "Which account explains why an Avudaiyarkoil mortar outlasts mortars five times stronger as a question of fracture mechanics rather than of strength, treating the lime cycle as a reaction that never finishes: calcination of aragonite valves at seven-eighty to eight-fifty against argillaceous sukkan-kal at nine-fifty to a thousand because a thin biogenic valve dead-burns far below the clinkering threshold at which calcrete silica combines into belite, drowning rather than sprinkling with an exotherm near minus sixty-five kilojoules per mole, then sub-micron portlandite after months under the pakkuva-kuzhi water blanket, and then the slow one, atmospheric carbon dioxide at four hundredths of a percent diffusing into the pore network, dissolving as carbonic acid, meeting calcium and precipitating calcite through amorphous calcium carbonate and metastable vaterite by the Ostwald step rule with the front diffusion-limited and depth proportional to the square root of time, fastest between fifty and seventy percent relative humidity and stalling when pores are either saturated so no gas enters or bone dry so nothing dissolves, an eleven point eight percent molar volume gain densifying the pores so that a thick foundation joint still holds uncarbonated portlandite at its core after seven centuries and self-heals a hairline crack that admits water and air; in which surki and sukkan-kal add a second independent set of amorphous silica and alumina reacting with calcium hydroxide into calcium silicate and aluminate hydrate gel, a set needing no carbon dioxide and proceeding under water, which is why damp courses and tank faces take the blended mortar and the sudhai skin never does; and in which pasaineer does four separate things of which only the fourth is the point, fermented aldonic acids and kadukkai galloyl and ellagitannin phenolics chelating calcium in solution and poisoning the fast calcite faces to suppress Ostwald ripening and force many small interlocked crystals, fenugreek galactomannan and jaggery colloids holding pore water sterically so a thirsty brick cannot burn a two-millimetre skin dry before it sets, surface-active ferment content entraining fine air and cutting water demand and so cutting drying shrinkage at source which is the real mechanism behind the anti-crazing reputation, and fourth the tensile crack blunting, since lime paste is a brittle ceramic of only point two to point eight megapascals in tension with a near-flat R-curve and the organic and fibre fraction installs a process zone ahead of the crack tip, galloyl-bridged films at calcite grain boundaries deflecting and twisting the crack path while panai-naar and sanal fibres bridge and pull out so the tip radius is blunted, the stress concentration drops and the work of fracture rises by close to an order of magnitude while the elastic modulus stays low at two to seven gigapascals, low strength and low stiffness and high work of fracture and a self-healing matrix together absorbing thermal and moisture movement as distributed micro-cracking that later re-carbonates shut, which is exactly what a stiff strong impermeable cement patch cannot do because it traps moisture, concentrates stress at its own edge and spalls the original it was meant to save?",
        "expected_slugs": [
            "concept-carbonation-crystallization-kinetics-and-organic-mucilage-tensile-toughening"
        ]
    },
    {
        "id": "CNM-06",
        "title": "A Geological Hinge Rather Than Good Shell: Matti Banks at Ninety-Seven Percent, Karisal Nodules at Eight-to-Eighteen Percent Silica, and a Brick-Field Whose Rejects Are Worth More Than Its Bricks",
        "query": "Which argument holds that Avudaiyarkoil became a lime haven not because it had good shell, since plenty of places had good shell, but because it sat on a geological hinge where three incompatible feedstocks lay within a single day's cart haul: the lower Vellar, the South Vellar and the Pambar reaching the Palk Bay between Mimisal and Manamelkudi, with the dredging villages of Mimisal and Kattumavadi working both the live estuarine banks and the raised sub-fossil chippi-medu mounds for matti, the Meretrix and Marcia clams, and aatru-chippi valves assaying ninety-seven to ninety-nine percent calcium carbonate, aragonitic, trace magnesium and almost no clay, which burnt low gives a lime that is white, fat, slow and extremely plastic and completely non-hydraulic, perfect for a sudhai skin and useless under water; ten to fifteen kilometres inland the karisal black-cotton tracts of Aranthangi carrying botryoidal sukkan-kal pedogenic calcrete nodules at six tenths to one and eight tenths of a metre depth, dug from pit-quarries only after the north-east monsoon has softened the clay, running eight to eighteen percent silica and alumina and burning hard to a feebly hydraulic lime carrying belite; and on the Vellar bank itself the chengal brick-fields supplying surki, with a pozzolanic window narrow enough to invert the economics of the yard, since clay fired between roughly six hundred and nine hundred degrees is reactive while vitrified clay is not, so that the brick-field's underburnt rejects and not its good bricks are the valuable feedstock and sorting rejects became a trade of its own with its own price and measure; so that because a lagoon district has shell and no calcrete, an inland karisal district has calcrete and no shell, and a brick town has surki and neither, this is the one place in the southern Pandya country where a mason could specify a mortar by use rather than accept whatever his district happened to produce, which is the real economic basis of the haven and the origin of the kalappu rules of pure shell lime for the sudhai skin, shell and surki for polished palingu-chunnam, and shell with calcrete and surki for damp courses and tank faces, a stratified specification still visible in a single wall section and the very means by which a conservator here distinguishes an original course from a later one?",
        "expected_slugs": [
            "concept-avudaiyarkoil-vellar-marine-estuarine-shell-banks-and-calcareous-terroir"
        ]
    },
    {
        "id": "CNM-07",
        "title": "The One Part of a Dravidian Temple That Is Consumed, a Dimensional Canon So a Later Hand Can Re-Model to the Same Tala Count, Three Tempos of Renewal Keyed to the Ashtabandhana Kumbabishekam & the Substitution of the Material",
        "query": "Which claim holds that sudhai is the one part of a Dravidian temple that is consumed, granite being quarried once while stucco is spent, so that the tradition's own ethic was renewal and never preservation, which is both why the figures survived for centuries and why they are being lost now: the classical record already carrying the implication, since Manimekalai and Silappadikaram describe ven-sudhai not as whitewash but as a modelled, figured, burnished and repainted medium with white viharas and maadam likened to moonlit silver and guardian bhuta figures on gateways, so that a sculptural and therefore a maintained stucco tradition is attested in literature before any surviving example of it exists in the fabric; the medieval Chola and Pandya canon then doing something more useful than admiring the figure by measuring it, proportion by tala-mana with the face as one tala, uttama-dasatala reserved for principal deities and navatala and astatala for attendants and dwarfish bhuta-ganas, set in a fixed superstructure vocabulary of hara parapets with kuta and sala pavilions, nasi and kudu horseshoe dormers under a kirtimukha, makara-torana arches, kodungai cornices, corner Nandis on the griva and directional deities in devakoshtha niches as prescribed in the Mayamata and the Silparatna, whose practical force in a stucco trade is exactly that a figure destroyed by weather can be re-modelled to the same tala count by a different hand a century later and still belong to the building, impossible for an idiosyncratic sculpture and the structural precondition of the maintenance cycle; that cycle running at three tempos, the annual kazhuvu-pani wash and limewash before the chief festival, the twelve-yearly sudhai-thirupani renewal keyed to the ashtabandhana maha-kumbabishekam at which the eight-ingredient ashtabandhanam cement of kungiliyam resin, beeswax, lac, red ochre, shell or limestone powder, kadukkai powder, fine sand and butter is renewed at the avudaiyar peetham joint while the gopuram stucco is recoated and repainted in the same campaign, and the generational rebuild of a tier; with Chola and Pandya kalvettu recording thirupani grants and assignments of paddy in kalam and kasu coin to plasterers and whitewashers and naming the sthapathi as documentary proof that recoating was endowed, scheduled and funded rather than occasional; and the conservator's dilemma following directly and not as a modern failure of care, since the very twelve-year campaign that kept these figures alive now destroys the historical surface when executed in cement and enamel instead of aged pakkuva-kuzhi putty, pasaineer and mineral earths, so that the honest reading is that this was always a repaired architecture and what has been lost is not the repairing but the substitution of the material?",
        "expected_slugs": [
            "concept-sangam-temple-sudhai-figurines-and-chola-pandya-architectural-canons"
        ]
    },
    {
        "id": "CNM-08",
        "title": "Avudaiyarkoil at 10.0800 / 79.0300, a Sanctum Holding Only the Avudaiyar Pedestal and No Murti, Three Feedstocks on One Hinge of Country, and a Finishing Town Unlike the Lagoon Lime Ports Downcoast",
        "query": "Which lime and stucco town of the southern Pandya country stands at lat 10.0800 lng 79.0300 in Aranthangi taluk of Pudukkottai district in the Marutham wet-paddy register, about twelve kilometres back from the Palk Bay strand on the lower Vellar and Pambar drainage between the dredging villages of Mimisal and Kattumavadi on the coast and the karisal black-cotton tracts of Aranthangi inland, whose temple is the Atmanathaswamy or Athmanathar shrine of Thirupperunthurai, the sanctum that famously holds no murti at all but only the avudaiyar pedestal, the formless worship from which the town takes its name, celebrated as the place of Manickavasagar and the Thiruvasagam and known architecturally for razor-thin stone chain and lattice work and stone-ribbed mandapa ceilings cut to imitate timber; a town whose lime haven is not built on that fame at all but on a geological hinge where three conditions coincide as nowhere else in the southern Pandya country, sub-fossil matti clam and aatru-chippi shell banks and raised chippi-medu mounds at the Vellar mouth running ninety-seven to ninety-nine percent calcium carbonate and burning to a white fat non-hydraulic lime fit for a sudhai skin, botryoidal sukkan-kal calcrete nodules in the Aranthangi karisal running eight to eighteen percent silica and alumina and burning to a feebly hydraulic lime for foundations and tank faces, and chengal brick-fields on the Vellar bank whose underburnt rejects grind to surki pozzolan; so that because a lagoon district has shell and no calcrete and an inland tract has calcrete and no shell and a brick town has neither, this is the one place where a mason could specify a mortar by use, and from that single advantage follow the kalappu blending rules, the three-pit mulgu-vadi-pakkuva slaking line, the moonru-kan chunnak-kalam continuous kilns, the six-and-a-half-metre karai-chekku troughs with their tandem urundai-kal rollers and the four-coat sudhai of the sthapathi households; a town whose economic clock was the twelve-year ashtabandhana kumbabishekam of its own and the surrounding Pudukkottai and Aranthangi temples, making it a quite different kind of place from the lagoon lime ports of Muthupet and Marakkanam along the coast, which were feedstock towns that shipped chunnam out in bags, while this one was a finishing town that consumed its own lime on its own gopurams and so is remembered as sculpture and not as an industry?",
        "expected_slugs": [
            "place-avudaiyarkoil-ancient-pandya-chunnam-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Country Lime Mortar Chunnam Surki Slaking & Temple Stucco Sudhai Sculpture")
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
