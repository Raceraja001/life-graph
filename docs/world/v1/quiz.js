// Quiz questions generated from the world's own data. Pure functions: no DOM, no randomness except `rnd`.
// Every question has exactly one correct option, and the prompt never contains the answer's name.

const T_REF = /\(?\bT-\d+(?:[, –-]+T?-?\d+)*\)?/g; // task numbers like (T-027) are noise
const stems = (name) => name.toLowerCase().split(/[_\W]+/).filter((w) => w.length >= 4);

/** Hide the answer's own name words inside a docstring so the question cannot give itself away. */
export function mask(doc, name) {
  let s = (doc || '').replace(T_REF, '').replace(/\s+/g, ' ').trim();
  for (const w of stems(name)) s = s.replace(new RegExp(w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\w*', 'gi'), '____');
  return s;
}

const label = (b) => `${b.d}/${b.name}`;
const pick = (arr, rnd) => arr[Math.floor(rnd() * arr.length)];
function shuffle(arr, rnd) { const a = [...arr]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }

function weighted(items, weightOf, rnd) {
  const ws = items.map(weightOf), total = ws.reduce((a, b) => a + b, 0); let r = rnd() * total;
  for (let i = 0; i < items.length; i++) { r -= ws[i]; if (r <= 0) return items[i]; }
  return items[items.length - 1];
}

export function makeQuestion(W, ctx) {
  const { notes = {}, stats = {}, rnd = Math.random } = ctx;
  const houses = W.buildings.filter((b) => !b.folded);
  const nameCount = {}; houses.forEach((b) => (nameCount[b.name] = (nameCount[b.name] || 0) + 1));
  const w = (b) => { const s = stats[b.mod] || { right: 0, wrong: 0 }; return Math.max(0.25, 1 + 3 * s.wrong - 0.5 * s.right + (s.right + s.wrong === 0 ? 1 : 0)); };

  const options = (right, pool, key, n = 4) => { // right + (n-1) distractors, distinct by label
    const seen = new Set([key(right)]), out = [right];
    const same = shuffle(pool.filter((b) => b.d === right.d && b.id !== right.id), rnd), other = shuffle(pool.filter((b) => b.d !== right.d), rnd);
    for (const b of [...same.slice(0, 2), ...other, ...same.slice(2)]) { if (out.length >= n) break; if (!seen.has(key(b))) { seen.add(key(b)); out.push(b); } }
    return out.length === n ? out : null;
  };
  const finish = (kind, prompt, opts, right, explainBid, extra = {}) => {
    const order = shuffle(opts, rnd);
    return { kind, prompt, options: order.map((o) => o.label ?? label(o)), answer: order.indexOf(right), bid: explainBid, mod: houses.find((h) => h.id === explainBid)?.mod, ...extra };
  };

  const builders = [];
  const withDoc = houses.filter((b) => b.loc > 60 && mask(b.doc, b.name).length >= 35);
  builders.push(['what', 4, () => { // docstring -> which file
    const b = weighted(withDoc, w, rnd), o = options(b, houses.filter((h) => h.loc > 60), label); if (!o) return null;
    return finish('what', `Which file is described like this?\n“${mask(b.doc, b.name)}”`, o, b, b.id);
  }]);
  const unique = houses.filter((b) => nameCount[b.name] === 1 && b.loc > 60);
  builders.push(['where', 2, () => { // file -> folder
    const b = weighted(unique, w, rnd), ds = W.districts.map((d) => d.id), right = { label: b.d, id: -1 };
    const opts = [right, ...shuffle(ds.filter((d) => d !== b.d), rnd).slice(0, 3).map((d) => ({ label: d, id: -2 }))];
    return finish('where', `In which folder of life-graph does “${b.name}” live?`, opts, right, b.id);
  }]);
  const withUsers = houses.filter((b) => b.calledby.some((x) => !W.buildings[x[1]].folded) && b.loc > 60);
  builders.push(['who', 3, () => { // which file imports X
    const x = weighted(withUsers, w, rnd);
    const users = x.calledby.map((p) => W.buildings[p[1]]).filter((u) => !u.folded);
    const bad = new Set([x.id, ...x.calledby.map((p) => p[1])]);
    const right = pick(users, rnd), pool = houses.filter((h) => !bad.has(h.id));
    const o = options(right, [right, ...pool], label); if (!o) return null;
    return finish('who', `Which of these files imports “${x.name}” (${x.d})?`, o, right, x.id, { explainRight: right.id });
  }]);
  const tours = (W.tours || []).filter((t) => t.steps.some((s) => s.frm != null));
  if (tours.length) builders.push(['tour', 2, () => {
    const t = pick(tours, rnd), st = pick(t.steps.filter((s) => s.frm != null), rnd);
    const from = W.buildings[t.steps[st.frm].b], right = W.buildings[st.b];
    const shared = stems(from.name).some((x) => x.length >= 5 && stems(right.name).includes(x));
    if (shared) return null; // the neighbour's name would hand over the answer
    const pool = t.steps.map((s) => W.buildings[s.b]).filter((b) => b.id !== right.id && b.id !== from.id);
    const extra = shuffle(houses.filter((h) => h.d !== right.d && h.id !== from.id), rnd);
    const opts = [right, ...pool, ...extra].filter((b, i, a) => a.findIndex((z) => label(z) === label(b)) === i).slice(0, 4);
    if (opts.length < 4 || !opts.includes(right)) return null;
    return finish('tour', `In the tour “${mask(t.title, right.name)}”, which file does “${from.name}” hand over to?\n(${mask(st.why.split('.')[0], right.name)}.)`, opts, right, right.id);
  }]);
  const noted = houses.filter((b) => notes[b.mod] && notes[b.mod].length >= 8);
  if (noted.length) builders.push(['note', 5, () => {
    const b = pick(noted, rnd), o = options(b, houses.filter((h) => h.loc > 60), label); if (!o) return null;
    return finish('note', `Your own note says:\n“${notes[b.mod].slice(0, 220)}”\nWhich file is that?`, o, b, b.id);
  }]);

  for (let tries = 0; tries < 30; tries++) {
    const [, , build] = weighted(builders, (x) => x[1], rnd), q = build();
    if (q && q.answer >= 0 && new Set(q.options).size === q.options.length) return q;
  }
  return null;
}
