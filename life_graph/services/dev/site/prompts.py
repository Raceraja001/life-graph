"""What each step of the site flow asks Claude for (steps.py runs them, flow.py orders them).

A run works in a folder prepared for its step and finds everything in it as files, so the
prompts stay short. The critic's prompt is critic.py; the brief extends the spec writer's
(services/dev/product_spec.py).
"""

from __future__ import annotations

BRIEF = """
This product is a WEBSITE, judged beside the best real sites of its kind. Its repository is
new, so there is no code to read. "Smallest version" means few pages, not a plain look. Add
one more key to the JSON, "site":
{"name": "the client's name; if the idea names none, one anybody would see is made up: no
   place, saint, founder or ordinary word that a real organisation could be named after",
 "audience": "who visits, on what device, what worries them, what they compare this with",
 "goal": "the one thing a visitor should do",
 "distinctive": "what this site does for its visitor that the others do not, concrete enough
   to design from, and possible today with words and drawing alone. Not a slogan",
 "voice": "how it speaks, with one example sentence",
 "languages": ["English"],
 "pages": [{"slug": "home", "title": "...", "purpose": "the question it answers"}],
 "key_page": "slug of the page where the goal is reached",
 "admired": [{"name": "short-id", "url": "https://...", "why": "what it does well"}]}
- 4 to 7 pages, "home" first. "key_page" is one of the others.
- The owner's sentence is the only thing known about the client. Everything else (times,
  timetable, buildings, rooms, staff, sizes, services, how they work) is unknown: never state
  it, give no example figures, and build nothing on photographs, quotes or results that
  nobody has. Find what is distinctive in the visitor's own worry, the decision they face, the
  language, the region's everyday life, or something useful the site can do for them.
- "admired": 6 real sites that are still online, best first, that designers admire for their
  art direction: a strong idea, type and composition. At least 3 from the same field; the rest
  cultural, civic or editorial. No software, app or marketplace home pages, and nobody famous
  for something other than their site. Their home pages are opened and photographed. Ideas
  only: nothing is copied from them.
- The criteria cover what the site must do (languages, forms, what staff see), not its look.
"""

CONTENT = """Write the words for this website before anyone designs it. brief.md has the brief.

Write content.md with the complete text of two pages, "home" and "{key_page}": every heading,
paragraph, link, button, form label, hint, error and confirmation message. Section by section,
in the order a visitor needs them. No layout or design notes.
- Languages: {languages}. Write each one fresh for its readers; never translate word for word.
  Tamil is natural, correct, modern written Tamil in Tamil script, the way a good Tamil
  newspaper or a thoughtful teacher writes, not officialese and not English sentence order.
- Say specific things. Answer what the visitor worries about, including the awkward
  questions. A sentence that any competitor could also print is cut.
- NEVER invent facts, testimonials, names of people, statistics, awards, results, prices,
  dates, years of experience, affiliations or promises. A fact only the client knows is
  written [[like this: what is needed]] in the text, at most 15 different ones. The page must
  still read well around them, so build it on things that need no such fact: what to look
  for, what to ask, how a visit goes, how the form works.
- Only the owner's own sentence in brief.md is known to be true. The rest of the brief is a
  plan, not evidence. A time of day, a room, a garden, a bus, a routine or a class is a fact
  like any other: mark it, or ask it as the visitor's question, or leave it out.
- A claim about how the client works ("we read every enquiry the same day") is a fact too.
  Mark it, or write it as something the client must confirm.
- Plain words, short sentences, no filler ("nurturing excellence", "holistic", "world-class").

Then read both pages again as the visitor, and fix what is vague, repeated or false.
Your answer is exactly one fenced ```json block and nothing else:
{{"placeholders": [{{"what": "the fact needed, in plain words", "where": "page and section"}}]}}"""

DIRECTIONS = """You are the creative director for this website. brief.md and content.md are the
brief and the real text. admired/ has screenshots of the sites it will be judged against;
library/, if present, has pages this owner approved before, with what they liked: they show
the standard, never a look to repeat. Open the images first.
{feedback}
Invent three home page designs that are truly different in idea, layout, type and palette. If
two could be described with the same sentence, replace one. Think of ten ideas, throw away
every one that would suit another organisation equally well, and keep the three furthest
apart. Each idea comes from something real in this subject: an object, a place, a habit, a
document, a sound, the script itself. The idea decides the layout; it is not decoration on a
standard page. One of them should feel risky. Do not use: a centred headline with two
buttons, rows of equal cards, gradients, glass, cream paper with a serif and terracotta.

Nothing is known about the client beyond the owner's sentence, so no design may rest on, or
draw as if real, their buildings, grounds, map, timetable, uniform, vehicles or people.

There are no photographs, and nobody may pretend there are. Imagery is drawn in code (SVG,
CSS, canvas) or is the type itself, so choose what can be drawn really well that way: flat
shapes, line, pattern, map, plan, diagram, lettering. Avoid realistic people and faces.

Fonts: Google Fonts families, at most 3 per design, different in each design, and not the
usual ones (Inter, Poppins, Playfair, Montserrat, Roboto). Every language needs a family made
for its script ({languages}), chosen for its character and at display size too.

Your answer is exactly one fenced ```json block and nothing else:
{{"directions": [{{"id": "a", "name": "2 to 4 plain words", "idea": "the idea in two plain
   sentences, for an owner who is not a designer", "first_screen": "exactly what is on the
   first screen, on a phone and on a desktop", "layout": "how the page is built and how it
   changes on the way down", "imagery": "what is drawn and how",
   "motion": "one meaningful movement, or none",
   "fonts": [{{"family": "...", "use": "..."}}],
   "palette": [{{"hex": "#000000", "use": "..."}}]}}]}}
with ids a, b and c."""

_LOOK = """You can see your work, and you must. `node tools/look.cjs` photographs it on a phone
(390) and a desktop (1440) down the whole page, writes look/*.jpg and reports broken links,
sideways scrolling and accessibility problems. Open the pictures with the Read tool. Look as a
demanding art director: what is clumsy, empty, cramped, misaligned, generic, badly drawn? Fix
it and look again, at least three times, the phone as carefully as the desktop."""

_CRAFT = """- Plain HTML, CSS and a little JavaScript. No framework, no external request of any kind.
- Semantic HTML, visible focus, AA contrast, 44px touch targets, `lang` on every change of
  language, reduced motion respected, no sideways scroll at 320px, readable without JavaScript.
- Tamil needs more line height (1.5 or more for text, 1.25 for headings), no letter spacing and
  no forced capitals. Check that no vowel sign is cut off and no word breaks badly.
- Use the words in content.md. You may cut or reorder; never add a fact. Show each [[placeholder]]
  as a short, clearly marked gap that is part of the design, not as raw brackets.
- Drawings show ideas and things everybody knows, never the client's own place or people.
- No invented logos, badges, people, reviews or numbers, and no stock-photo boxes.
- A language choice, if there is one, really works."""

DESIGN = """Design and build one home page. It will be put in front of the owner beside two rival
designs, and judged against the sites in admired/ by a critic who knows nothing of your effort.

Read brief.md, content.md and direction.md (your design idea; the last part lists the rivals'
ideas, so stay away from them). Open the images in admired/, and in library/ if it exists: work
this owner approved before. They set the standard; copy nothing from them.

Build the complete page in design/: index.html, with more files beside it as you like. The
fonts are in design/fonts (fonts.css has the @font-face rules; use relative paths).
{craft}
- Links to pages that do not exist yet go to "#".
- Take the idea all the way. Draw the imagery with care: build it up from many considered
  shapes, not three circles and a triangle. Make the first screen something people remember,
  and give the rest of the page the same attention, down to the footer.
- Under 1.5 MB in all.

{look}

Finish with two plain sentences for the owner about the design."""

FIX = """The design in design/ was reviewed by a critic who saw only screenshots. Fix what they
found. brief.md, content.md and direction.md are the assignment; admired/ is the standard.

<critique>
{critique}
</critique>

Solve the cause, not the symptom. Where the critic finds the whole thing ordinary, redo that
part boldly instead of adjusting it. Keep what they told you to keep. If one point is plainly
wrong, leave it and say why.
{craft}

{look}

Finish with two plain sentences about what changed."""


def design() -> str:
    return DESIGN.format(craft=_CRAFT, look=_LOOK)


def fix(critique: str) -> str:
    return FIX.format(critique=critique, craft=_CRAFT, look=_LOOK)
