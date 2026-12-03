---
version: 1
---
These apply to every screen of every app, whichever model builds it. They sit under the app's own design kit
(DESIGN.md): the kit decides how things look, these rules decide what every screen must do.

**Phone first**
- Design and check every screen at 390px wide first, then widen it. Nothing scrolls sideways.
- Every tap target is at least 44x44px: buttons, list rows, icons, checkboxes and radios with their label.
- Body text is at least 16px. Put the main action where a thumb reaches it on a phone.

**Contrast and names**
- Text meets WCAG AA: 4.5:1, or 3:1 for large text, input borders and focus rings. Pair each background with
  its own foreground role from the kit (bg-card with text-card-foreground): those pairs are pre-checked.
- Label in name: a control's accessible name contains its visible label. Icon-only buttons get an aria-label;
  a button with visible text never gets a different aria-label.
- Every input has a visible label.

**Every state**
- Every page, list or panel that shows data has an empty state (what belongs here, and the action that adds
  it), a loading state (placeholders shaped like the content) and an error state (what failed, and a retry).

**Decisions and words**
- Anything the person must decide is one tap away from where they see it, never behind a menu.
- Plain words: short sentences, everyday words, sentence case. Buttons name the outcome ("Add habit", not
  "Submit"). No jargon, no exclamation marks.

**How to work**
- Large UI changes (a new page, a redesign, several screens at once) start with a mockup the owner approves
  before any code.
- Use only the design kit's tokens and components; never hard-code colours, sizes or fonts.
- Before finishing: run `ui-check` when it is available and fix every finding it marks new, and run the
  project's own checks (`npm run check` in a design-kit app).
