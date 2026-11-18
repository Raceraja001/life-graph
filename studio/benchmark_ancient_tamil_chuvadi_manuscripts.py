#!/usr/bin/env python3
"""
Benchmark: Ancient Tamil Palm Leaf Manuscript Chuvadi Calligraphy & Iron Stylus Incising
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
        "id": "CHV-01",
        "title": "Mature Fan-Leaf over Kuruthu Spear, the Brass Nine-Viral Sizing Batten, Kudamurutti Dew-Retting & the Surul Coil Instead of the Stone Press",
        "query": "Which Thiruvaiyaru ribbon trade of the Aiyarappar thirumadam copying sheds breaks with every tender-spear curing craft at the tree by cutting the fully opened mature fan-leaf of the bund palmyra and passing over the unopened kuruthu spear, because the mutt copyists wanted a stiff ribbon that holds its nine-viral gauge for two centuries rather than a soft one that writes easily and buckles: leaves taken in the Panguni dry spell are stripped of midrib and slit lengthwise against a brass sizing batten into ribbons of a fixed nine finger-widths, three and a half to four and a half centimetres by thirty to thirty-eight, then laid overnight on the Kudamurutti sandbank for dew-retting that softens only the marginal fibre the batten could not dress; the retted ribbons go into a wide copper kodam of turmeric-rhizome decoction held deliberately at a sub-boil of seventy to eighty degrees for two and a half hours because a rolling boil throws the ribbon edge into a standing wave no later pressing removes; and instead of stone-weight pressing they are wound wet into tight surul coils around a turned palmyra-wood uruttu roller under the shaded thinnai eaves for six to nine days, the coil setting a permanent longitudinal camber that makes the folio self-stiffening at eight to ten percent moisture, after which the scribe braces the stylus nearly stationary in the right fist, uses the left thumbnail as fulcrum and backstop, and draws the leaf past the point so that a torn folio is read as a slipped thumb?",
        "expected_slugs": [
            "technology-seasoned-palmyra-ribbon-turmeric-boiling-and-iron-stylus-incising"
        ]
    },
    {
        "id": "CHV-02",
        "title": "The Mai-Kavi Clay Dome over an Iluppai Mahua Flame, the Kadukkai-Bound Mai-Urundai Pellet, the Oram-Thudaippu Vasambu Wipe & the Thai-Month Marundhu-Thadaval",
        "query": "Which Thiruvaiyaru blackening and re-oiling cycle treats the soot as a stored shelf commodity mixed fresh for nothing, and treats the annual re-rubbing as a calendar observance of the Aiyarappar mutt rather than a repair triggered by damage: soot is raised under the mai-kavi, an inverted unglazed clay collecting dome set a hand above a cotton wick burning iluppai mahua oil, preferred over a sesame flame because the mahua flame runs cooler and sootier and throws a finer, greasier, less gritty carbon that packs a narrow groove without scoring the leaf plane; the dome is scraped out every few hours and the powder worked with a strong kadukkai myrobalan decoction into a thumb-sized mai-urundai pellet, the tannin binder giving the carbon something polar to hold with and letting a whole season's soot be stored dry and slaked only when a bundle is ready; blackening is then a two-wipe operation, a stiff pad driving the slaked pellet across the line of writing to force carbon down into the incisions, followed by the oram-thudaippu, a soft cloth carrying lemongrass oil in which vasambu sweet-flag rhizome has been steeped, so that one stroke both clears stray carbon off the uncut plane and lays down the insect-repellent film; and thereafter the bundle enters the marundhu-thadaval, in which once a year timed to the Thyagaraja Aradhana in the month of Thai every folio in the mutt is unstrung, wiped again and restrung with fresh camphor and bruised vasambu sachets?",
        "expected_slugs": [
            "technology-carbon-lampblack-and-aromatic-lemongrass-oil-ink-rubbing-preservation"
        ]
    },
    {
        "id": "CHV-03",
        "title": "One Load-Bearing Kuzhi and One Slack Registration Hole, the Panai-Narambu Cord on a Cotton Core, the Moonru-Mudichu State Flag & the Kurippu-Edu Count Leaf",
        "query": "Which bound object does the Thiruvaiyaru mutt shelve, built to be found again and audited rather than merely protected: a sarakku-kattu of sixty to a hundred and twenty folios between two boards, pierced asymmetrically on purpose so that a single large kuzhi in the left margin carries the running cord and serves as the pivot on which folios are fanned for reading, while a second smaller hole set at the right-hand third takes a slack registration thread that bears no load at all and exists only to hold sequence so a folio cannot be transposed while the main cord is open; boards of teakwood cut across the grain and wax-finished rather than oiled, the upper face bearing the shed's incised nandi-and-kodimaram provenance device; a tie that is deliberately not silk but a twisted palmyra-fibre panai-narambu cord laid up around a soft cotton core so the stiff outer fibre takes the abrasion at the hole while the core stays supple, finished with the moonru-mudichu whose one, two and three turns are read at the chest as open, closed and sealed through the Thai re-oiling; each cord ending in a manjitti madder-dyed kunjam tassel whose colour codes the shelf register, with narrow palm-leaf sittu title tags hung from it so a bundle is identified without unstringing; and a first folio that is never text but a kurippu-edu colophon leaf carrying title, scribe, folio count and dated attestation, the whole kept in a jackwood chuvadi-petti chest on short legs clear of the floor?",
        "expected_slugs": [
            "artifact-perforated-chuvadi-leaf-bundles-wooden-binding-boards-and-cord-tassels"
        ]
    },
    {
        "id": "CHV-04",
        "title": "Three Nibs Graded by Radius for Interlinear Commentary, the Bone-Meal Pack Case-Hardened Failure Mode, the Thulai-Oosi over a Lead Backing Block & the Brass Val-Arival Stain Argument",
        "query": "Which Thiruvaiyaru desk kit forged at the kollan smithy on the Vettar bank is a graded set of single-purpose tools rather than one clever instrument with a point at one end and a blade at the other: three styluses differing in nib radius and nothing else, the perum-ezhuthani at about a quarter millimetre for running body text, the siru-ezhuthani at about fifteen hundredths for the interlinear commentary a mutt copy always carries above its base text, and the short stubby kuritham kept for section marks and the colophon; nibs brought up by packing forged blanks in a sealed clay box with charcoal and crushed bone meal and soaking them overnight so carbon migrates into the surface only, then water-quenching and drawing the temper back over coals to a straw colour, which leaves a hard skin on a tough unhardened core so the point abrades blunt instead of snapping off inside a groove, the smith engineering the failure mode rather than the hardness; a thulai-oosi piercing awl kept as a separate tool, a tapered square shank in a palmyra-root handle that cuts at four corners and clears its own debris, driven through a stack of folios resting on a lead backing block so the point emerges fully and the hole is punched clean through instead of torn out of the far face; and a val-arival crescent brass blade for sizing, brass being a chemical choice and not a cheap substitute for steel because an iron edge working wet turmeric-boiled leaf leaves an iron-tannin stain along the cut that darkens for years and eats the margin inward?",
        "expected_slugs": [
            "artifact-sharp-pointed-steel-ezhuthani-styluses-and-curved-leaf-sizing-knives"
        ]
    },
    {
        "id": "CHV-05",
        "title": "Washburn Rise in an Eighty-to-Hundred-Forty-Micrometre Open Channel, Pi-Stacking on Torn Sclerenchyma, the Cutin Low-Energy Plane & Terpene Glass-Transition Depression",
        "query": "Which physics explains why a rubbed carbon suspension stays in a Thiruvaiyaru incision and leaves the leaf beside it, read as capillarity, surface energy and polymer plasticization rather than as pigment chemistry: an incised groove is an open capillary channel roughly eighty to a hundred and forty micrometres across that the oil-carbon suspension enters by Washburn capillary rise, fill length going as the square root of time and scaling with groove width and inversely with carrier viscosity, which is why a thin volatile carrier wets a narrow groove to the bottom while a thick oil bridges the mouth and leaves the channel hollow beneath a skin that lifts out whole; retention is then an adsorption event, the carrier evaporating and leaving carbon aggregates of twenty to sixty nanometres pinned onto freshly torn lignin-rich sclerenchyma whose aromatic rings and high roughness factor hold them by van der Waals contact and pi-stacking with no binder film involved; the uncut plane wipes clean because the intact epidermis is a cutin-and-wax low-surface-energy face with almost no roughness to key into, which makes the contrast between letter and ground a surface-energy contrast the stylus itself created; and the annual essential-oil wipe works as plasticization, terpenes partitioning into the hemicellulose and amorphous cellulose fraction, inserting between chains, raising free volume and lowering the local glass transition so a folio that had gone glassy regains flex, while the oil film flattens the moisture-sorption hysteresis that drives the seasonal swell-and-shrink micro-cracking fatigue?",
        "expected_slugs": [
            "concept-lignocellulosic-micro-groove-ink-retention-and-essential-oil-plasticization"
        ]
    },
    {
        "id": "CHV-06",
        "title": "Amplitude Not Mean: a 68-to-82 Percent Damped Band over a Two-Metre Water Table, the North-Face Thinnai, the Twin Freshet and Karthigai Hazards & the Aadi Airing on Granite",
        "query": "Which argument holds that a palm-leaf archive on the Kaveri bank at Thiruvaiyaru survived because of a damped riverbank microclimate rather than in spite of a wet one, and what management regime the Aiyarappar mutt built on top of it: with five river courses around the town the water table sits only two to three metres under the Marutham clay loam, so steady subsoil evaporation holds the air above it in a narrow band and inside the thick lime-plastered brick rooms the daily relative humidity swing is compressed to roughly sixty-eight to eighty-two percent against a far wider excursion outdoors, which matters because leaf is destroyed by the amplitude of the humidity cycle and not by its mean, each swing driving one swell-and-shrink fatigue event, so a steady damp room is kinder to a bundle than a dry room that breathes; the copying thinnai is set on the north face where it never takes direct sun and where the evening river breeze crosses before it has picked up heat off the open paddy; two periods are treated as hazardous rather than one, the Aani to Purattasi Kaveri freshet when the irrigation season lifts the local water table and the Aippasi and Karthigai north-east monsoon whose wind-driven rain wets shelving and wall faces the summer never reaches; and against them the mutt runs one active intervention, the annual Aadi-month edu-kaaya-vaippu, carrying every bundle at midday onto the radiating granite floor of the Sapthasthanam mandapam where relative humidity falls briefly below fifty percent, airing them a few hours and returning them before dusk, with standing rules of no open lamp in the chuvadi room, chests on legs against the silverfish and palm-leaf borer, and nothing stacked against an outer wall?",
        "expected_slugs": [
            "concept-thiruvaiyaru-kaveri-alluvial-monastery-scriptoria-and-chuvadi-library-ecology"
        ]
    },
    {
        "id": "CHV-07",
        "title": "Paadam Subordinate to Nothing until the Tokai, the Ezhuthi Mudiththa Colophon as Citable Authority, Mula- against Urai-Chuvadi & Paadha-Bedham as the Gift of a Crowded Shelf",
        "query": "How did Tamil learning move from a transmission held in memory to one held in bundles, and what did the bundle do to scholarship once it existed: the pivot is the tradition's own distinction between paadam, the received recitation carried by a lineage of reciters, and edu, the written copy on leaf, with the crucial point that for centuries the edu was subordinate, a prompt and an insurance against the death of a reciter rather than the authority itself, so that a written text was a memorandum about a performance; what shifted the balance was anthologising, because the tokai act that produced Ettuthogai and Pathuppattu is an editorial technology and not a literary one, selecting, ordering and closing several hundred poems by named poets being impossible for unaided memory and presupposing a physical archive where exemplars can be laid side by side, compared and counted, so that the existence of the anthology is evidence of a shelf; once the collection was a stack of leaves authority migrated to the colophon, the ezhuthi mudiththa completion formula with scribe, patron and date converting anonymous recitation into an attributable document that could be pointed at and cited; Chola-period mutt and temple copying grants then made the copy a standing endowed activity, and scholarship reorganised around the object by splitting the fixed mula-chuvadi base text from the urai-chuvadi commentary that could grow without disturbing it; and the commentators Ilampuranar, Senavaraiyar, Perasiriyar, Nachinarkiniyar and Deivachilaiyar argued across bundles in exactly this apparatus, maturing into paadha-bedham, the discipline of recording variant readings collated across exemplars instead of silently correcting them, which only a shelf of competing copies makes thinkable?",
        "expected_slugs": [
            "concept-sangam-oral-to-epigraphic-codification-and-medieval-chola-chuvadi-scholasticism"
        ]
    },
    {
        "id": "CHV-08",
        "title": "Thiruvaiyaru at 10.8800 / 79.1000, the Five Branching Rivers below Kallanai, Aiyarappar and the Sapthasthanam Head Shrine & a Working Shop Unlike the Royal Archive Downriver",
        "query": "Which scribal town of the Kaveri delta lies at lat 10.8800 lng 79.1000 in Thanjavur district of old Chola-Nadu in the Marutham wet-paddy register, thirteen kilometres up the north bank from Thanjavur city and a short way below the Kallanai Grand Anicut that splits the river and makes the whole delta work, a town whose name is its geography since aiyaru means the five rivers and the Kaveri arrives while the Kudamurutti, Vennar, Vettar and Vadavar branch away around it, leaving it on a slightly raised tongue of clay loam between distributaries, high enough not to flood and low enough to sit over a shallow water table; at whose centre stands the great Aiyarappar or Panchanadeeswarar temple with the Dharmasamvardhini shrine as head of the seven-shrine Sapthasthanam circuit linking it to Thiruppazhanam, Thiruchotruthurai, Thiruvedhikudi, Thirukkandiyur, Thirupoonthuruthi and Thirtuneipper and binding those villages into one ritual and administrative body; which also holds the samadhi of the composer Thyagaraja and the Aradhana at Pushya Bahula Panchami in Thai that made it a town of continuously performed and therefore continuously copied text; and in which three conditions coincide as nowhere else in the delta, boundary palmyras standing in quantity on the ayacut bunds as a free by-product of irrigation, a damped microclimate over a water table two to three metres down, and mutts, oodhuvar reciters and endowed copying grants rich enough to pay scribes in paddy year after year, making it a working monastic shop quite unlike the king's acquired Saraswathi Mahal collection downriver?",
        "expected_slugs": [
            "place-thiruvaiyaru-ancient-cholanadu-chuvadi-haven"
        ]
    }
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=" * 80)
    print("BENCHMARK: Ancient Tamil Palm Leaf Manuscript Chuvadi Calligraphy & Iron Stylus Incising")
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
