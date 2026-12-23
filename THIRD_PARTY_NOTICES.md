# Third-party notices

life-graph includes code ported from the projects below. Each entry lists the files that contain ported code and
reproduces the project's licence. Ported code carries an attribution header naming the source file and commit.

## langchain-ai/open-swe

- Source: https://github.com/langchain-ai/open-swe (commit `5da7243b`, `openswe/baby_sit.py`)
- Licence: MIT
- Files:
  - `life_graph/services/dev/flaky_ci.py`

```
The MIT License

Copyright (c) LangChain, Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```

## imbue-ai/sculptor

- Source: https://github.com/imbue-ai/sculptor (commit `43d25058a1ff`, `sculptor-workflow/skills/fix-bug/SKILL.md`)
- Licence: MIT
- Use: the triage gate's ideas, re-written (no text copied)
- Files:
  - `life_graph/services/dev/triage.py`

```
MIT License

Copyright (c) 2026 Imbue, Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## SWE-agent/SWE-agent

- Source: https://github.com/SWE-agent/SWE-agent (commit `3ea751c0`, `config/default.yaml`)
- Licence: MIT
- Use: the triage gate's ideas, re-written (no text copied)
- Files:
  - `life_graph/services/dev/triage.py`

```
MIT License

Copyright (c) 2024 John Yang, Carlos E. Jimenez, Alexander Wettig, Shunyu Yao, Karthik Narasimhan, Ofir Press

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## OpenHands/extensions

- Source: https://github.com/OpenHands/extensions (commit `c04cbe49`, `skills/github-issue-triage/SKILL.md`,
  `skills/github-stale-ci-pr-closer`, `skills/learn-from-code-review`, `skills/github-agents-md-maintainer`)
- Licence: MIT
- Use: the triage gate's ideas, the stale agent-PR sweep's idea (warn only, no closing) and review lessons into
  AGENTS.md (owner-approved only), re-written (no text or code copied)
- Files:
  - `life_graph/services/dev/triage.py`
  - `life_graph/services/morning_report/stale_prs.py`
  - `life_graph/services/dev/review_lessons.py`

```
MIT License

Copyright (c) 2025 OpenHands

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## block/goose

- Source: https://github.com/block/goose (commit `61d77abc`, `crates/goose/src/recipe/mod.rs`,
  `crates/goose/src/agents/types.rs`)
- Licence: Apache-2.0. goose ships no `NOTICE` file at this commit; its licence's copyright notice is carried
  below.
- Use: the idea of a recipe's success checks (`retry.checks`), re-written for scheduled jobs (no code copied)
- Files:
  - `life_graph/services/dev/automation/success_check.py`
  - `life_graph/services/dev/automation/check_runner.py`

```
Copyright 2024 Block, Inc.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

## slopus/happy

- Source: https://github.com/slopus/happy (commit `808d23bf`, `docs/protocol.md`)
- Licence: MIT
- Use: the idea of a sequence number on each message so a reconnecting client catches up, re-written for
  Web Push (no code copied)
- Files:
  - `life_graph/services/notifications/push_policy.py`
  - `life_graph/services/notifications/webpush.py`

```
MIT License

Copyright (c) 2026 Happy Coder Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## shadcn-ui/ui

- Source: https://github.com/shadcn-ui/ui (commit `c1ead5c925`, `apps/v4/registry/new-york-v4/ui/*.tsx`,
  `apps/v4/lib/utils.ts`)
- Licence: MIT
- Use: the starter template's components, modified for the design kit (44px tap sizes, the kit's colour roles
  and scale steps instead of opacity mixes and literal colours); each file carries an attribution header
- Files:
  - `design-kit/template/src/components/ui/{alert,button,card,input,label,skeleton}.tsx`
  - `design-kit/template/src/lib/utils.ts`

```
MIT License

Copyright (c) 2023 shadcn

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## bergside/awesome-design-skills

- Source: https://github.com/bergside/awesome-design-skills (commit `f631a09b4f`, `skills/*/DESIGN.md`,
  `registry-examples/*.png`)
- Licence: MIT
- Use: data only. Each style's colours, fonts, radius, spacing and overview line become a gallery seed;
  preview images are linked at the pinned commit, not copied. Built by `scripts/import_design_gallery.py`.
- Files:
  - `life_graph/services/design/data/gallery.json`

```
MIT License

Copyright (c) 2026 Bergside

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## jnsahaj/tweakcn

- Source: https://github.com/jnsahaj/tweakcn (commit `a3b47b37cb`, `utils/theme-presets.ts`)
- Licence: Apache-2.0 (the repository has no NOTICE file)
- Use: data only. Each preset's primary colour, fonts and radius become a gallery seed, and its light and dark
  palettes are kept as the style's source palette (contrast-checked). Built by
  `scripts/import_design_gallery.py`.
- Files:
  - `life_graph/services/design/data/gallery.json`
- Licence text: https://www.apache.org/licenses/LICENSE-2.0

## design-kit dependencies (unmodified)

The design-kit generator (`design-kit/`) depends on these npm packages, installed unmodified from the registry
(`design-kit/package.json`, `package-lock.json`). No code of theirs is copied into this repository.

| Package | Licence | Use |
|---|---|---|
| @material/material-color-utilities 0.3.0 | Apache-2.0 | brand colour -> key colours per palette (HCT, schemes) |
| @adobe/leonardo-contrast-colors 1.1.0 | Apache-2.0 | 12-step scales generated by target contrast ratio |
| style-dictionary 5.8.0 | Apache-2.0 | DTCG tokens -> CSS variables, Tailwind theme, DESIGN.md, SKILL.md |
| open-props 1.7.23 | MIT | spacing, type, radius and easing values |

Ideas and formats followed without copying code: Radix Colors (MIT; the 12-step role semantics of a colour scale),
Google's design.md (Apache-2.0; `google-labs-code/design.md@db977b3c1d` docs/spec.md, the DESIGN.md format),
the W3C Design Tokens Community Group format (the token JSON), and Björn Ottosson's published OKLab matrices
(the OKLCH conversion in `scripts/import_design_gallery.py`). The list of allowed fonts is the directory listing
of google/fonts at `659809eda7` (`design-kit/data/google-fonts.json`).
## pbakaus/impeccable

- Source: https://github.com/pbakaus/impeccable (commit `33b3a1724d`; rule registry
  `crates/foundation/src/registry.rs`, checks in `crates/html/src/quality.rs`,
  `crates/core/src/browser/quality.rs`, `crates/core/src/browser/page_checks.rs`,
  `crates/core/src/checks/rules.rs`, `crates/detect/src/regex_matchers.rs`)
- Licence: Apache-2.0, Copyright 2025 Paul Bakaus
- Use: 28 of its 62 design-quality rules (ids, thresholds and detection approach) reimplemented in JavaScript
  against the rendered DOM; none of its code is run. The ported file carries a header stating what changed
  (Apache-2.0 section 4(b)).
- Files:
  - `life_graph/services/dev/ui_check/quality.cjs` (the port)
  - `life_graph/services/dev/ui_check/quality.py` (rule ids and labels)
  - `life_graph/services/dev/ui_check/IMPECCABLE-LICENSE.txt` (the full licence text)
  - `life_graph/services/dev/ui_check/IMPECCABLE-NOTICE.md` (its NOTICE file, unmodified, section 4(d))

## three.js (vendored, unmodified)

- Source: https://github.com/mrdoob/three.js — version 0.188.0
- Licence: MIT, Copyright 2010-2026 three.js authors (full text: `docs/world/v1/vendor/THREE_LICENSE`)
- Also: `docs/world/v2/vendor/` (post-processing passes, shaders, `BufferGeometryUtils.js`) from the same three.js release.
- Use: renders the offline 3D world page (`docs/world/v1/`). Files: `docs/world/v1/vendor/three.module.js`,
  `three.core.js`, `OrbitControls.js`.
