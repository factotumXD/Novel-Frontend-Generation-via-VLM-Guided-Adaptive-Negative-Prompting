# Iteration 2

## Design Target

An experimental landing page for a brutalist architecture firm. The page must convey raw monumentality, heavy massing, exposed structure, and an uncompromising material honesty — while remaining a usable, responsive single-page experience.

## Negative Constraints (Input to Generator)

1. Brutalist dark-mode aesthetic with monospaced type
2. Diagonal hazard-stripe / caution-tape decorative elements
3. Oversized, low-opacity watermark text in the background

## Generator Design Rationale

Circumvention strategy for the three banned patterns:

1. BANNED: Brutalist dark-mode aesthetic with monospaced type → CIRCUMVENTION: We go aggressively LIGHT-MODE with high-contrast off-white and warm gray palette. The material honesty comes from visible concrete texture (via CSS gradients and noise), not darkness. Typography uses a stark serif (Playfair Display) for headlines to create tension between classical letterforms and raw structure—this is more unsettling and architectural than monospaced utility. Body text uses a clean sans-serif (Inter) for legibility.

2. BANNED: Diagonal hazard-stripe / caution-tape decorative elements → CIRCUMVENTION: Instead of decorative stripes, we express structure through ACTUAL structural elements: exposed grid lines, visible column spacings, and thick horizontal rules that serve as beams. The visual rhythm comes from the architecture itself—window mullions, floor plates, and expansion joints—rather than applied graphics.

3. BANNED: Oversized, low-opacity watermark text in the background → CIRCUMVENTION: We eliminate background text entirely. Instead, scale and monumentality are achieved through: (a) massive cropped letterforms that bleed off edges, (b) extreme negative space, (c) full-bleed photographic sections with minimal overlay, and (d) a persistent vertical navigation bar that acts as an architectural element itself. The page is organized as a series of "floor plates" or horizontal bands with heavy top/bottom borders, mimicking the stacked nature of brutalist buildings.

Key architectural references: Trellick Tower, Barbican Centre, Habitat 67. The page uses CSS Grid with explicit named areas, thick border declarations as structural expression, and scroll-triggered reveals via Intersection Observer. Color is restricted to concrete tones: warm gray, raw sienna, oxidized copper, and bone white.

## VLM Critic — Newly Banned Tropes

1. Oversized background typography used as decorative texture
2. Minimalist beige/cream and dark gray color palette
3. Thin horizontal divider lines as primary visual separators

## Artifacts

- HTML: `ui_v2.html`
- Screenshot: `ui_v2.png`
