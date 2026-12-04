# Design (UI/UX)

> Visual and interaction guidelines for the project's UI: design system, tone,
> layout principles, accessibility. It covers how the interface looks and
> behaves — not how the frontend code is structured (`code_style.md`). It
> applies only to projects with a user interface (see `guidelines/workflow.md`).

## Design system / visual language

One dark theme, defined once in `app/ui/theme.py`; screens import its semantic
tokens and never hardcode Material palette constants.

| Token group | Value | Used for |
|---|---|---|
| Surface stack | `#141416`, containers `#1B1B1E`–`#2A2A2E` | Page background and elevated panels. |
| Accent | `#E57373` on `#2B0F0D` text | Selection, primary actions, highlights. |
| Warning | `#DDB36A` on `#33290F` | Cautionary hints, edit-mode banners, archive mode. |
| Danger/error | `#FF6E63` on `#3A1411` | Errors and destructive confirmations. |
| Success | light neutral `#E3E3E3` | Positive confirmations (no green in the palette). |
| Balance banner | `#FAFAFA` background, `#1A1A1A` figures | The single most prominent number in the app. |

- Type scale: screen titles `size=20` bold, body text at Flet's default size,
  secondary text and captions at 11–13 in a muted token.
- Spacing: 10 px between controls in a row; two-panel screens use
  `spacing=10`, `expand=True` and a `VerticalDivider(width=1)`.
- Icons are Flet's Material set (`ft.Icons.*`). The navigation is a custom rail
  (not `ft.NavigationRail`, which cannot highlight a full-width destination),
  one destination per screen.
- Screens are laid out for a desktop window; responsiveness beyond keeping them
  usable is not a goal.
- Shared widgets: the cash/QR `payment_split` control, the custom calendar
  dialog (Flet's `DatePicker` renders blank in this version's web client), status
  text lines and confirmation dialogs for destructive actions.

## Interaction principles

- **The balance is the hero.** Available cash/QR/total is mounted once in the
  shell's off-white banner, above every screen. Nothing competes with it.
- **The acting user is always visible.** The user bar stays at the top on every
  screen and is never removed or shrunk; logout sits quietly at its right end.
  While browsing an archived ledger the bar is replaced by an equally prominent
  read-only banner naming the file.
- **Low friction first.** The common path is one or two clicks: "mark debt as
  paid" has no dialog, a plain sale needs no customer data, no optional detail
  is ever required. Abono (partial payment) costs one extra step and is always
  available — a system that refuses a legitimate partial payment is a bug.
- **The manual price override stays quiet.** A small secondary control on a cart
  line, never a visible field, and the line is marked once changed: possible but
  never accidental.
- **History is described in business facts.** "Venta editada por Ana — $30.00",
  never `logical_id`, `version`, `superseded_at` or `deleted_at`.
- **A recorded discrepancy is never "fixed".** A cash count shows "La caja
  cuadra" / "Faltan $ X" / "Sobran $ X" and offers no correction.
- **Read-only is structural.** In an archived ledger the write controls are not
  mounted at all (not merely disabled) and the menu offers only "close".
- Tone: plain Spanish as spoken in the shop ("¿Quién está trabajando ahora?",
  "Fiado", "Arqueo"), no technical vocabulary.

## Accessibility requirements

- Text colours are chosen to clear WCAG AA (4.5:1) against their background; the
  pairs the app relies on are listed at the top of `app/ui/theme.py`, and a
  palette change re-checks them there.
- Colour is never the only signal: status messages carry text, change-type
  badges carry a word, and archive mode carries the "SOLO LECTURA" label.
- No formal accessibility audit has been run; the two rules above are the
  commitment until one is.

## Reference material

- `app/ui/theme.py` — the palette and semantic tokens (source of truth).
- `app/ui/strings_es.py` — every user-facing string, in Spanish.
- `docs/user/tutorials/getting-started.md` — the flow a new user follows.
- `docs/dev/how-to/manual-qa.md` — the interaction checklist each screen passes.
