# Iteration 2

## Design Target

An experiential product page for a premium mechanical keyboard enthusiast shop named 'Click & Clack'.

## Negative Constraints (Input to Generator)

1. Dark mode with neon accent colors and excessive negative space
2. Minimalist hero section with oversized sans-serif typography and vague aspirational tagline
3. Floating card UI with subtle gradients and pill-shaped buttons for product configuration

## Generator Design Rationale

Circumvention Strategy for Iteration 2:

1. BANNED: Dark mode with neon accents and excessive negative space → We use a warm, light-dominant palette with cream, parchment, and terracotta tones inspired by vintage workshop environments. The page feels like a well-lit artisan studio, not a cyberpunk void. Accent colors are muted brass and oxidized copper, not neon.

2. BANNED: Minimalist hero with oversized sans-serif and vague tagline → We employ a dense, information-rich hero with a modular grid layout. Typography uses a serif display face (Playfair Display) for headings, paired with a condensed sans-serif for data. The hero contains actual product specifications, workshop narrative, and tactile imagery rather than empty aspiration.

3. BANNED: Floating card UI with subtle gradients and pill buttons → We use flat, bordered panels with visible grid lines, hard shadows, and rectangular buttons with sharp corners. Product configurations use segmented controls with visible boundaries, not floating pills. No gradients; instead we use solid fills, crosshatch textures, and 1px borders.

Design Approach for Iteration 2:
- Layout: Asymmetric bento-grid hero with no single dominant image; instead, a collage of keyboard components, switch diagrams, and workshop photography
- Color: Warm off-white (#F7F3E8) background, deep brown (#3E2723) text, terracotta (#C65D3B) and brass (#B8860B) accents
- Typography: Playfair Display for headlines (serif, editorial), IBM Plex Sans Condensed for UI elements, JetBrains Mono for technical data
- Texture: Subtle noise overlay and grid paper background to evoke technical drawing sheets
- Interactions: Hover states reveal technical specifications; no smooth blur transitions, instead use instant color swaps and visible state changes
- Product configurator: Exposed toggle switches (like physical hardware) rather than pill buttons; rectangular color swatches with borders; quantity stepper with visible +/- buttons

## VLM Critic — Newly Banned Tropes

1. Muted earth-tone color palette with burnt orange accents
2. Technical grid background pattern evoking engineering blueprints
3. Minimalist serif typography paired with all-caps monospace labels

## Artifacts

- HTML: `ui_v2.html`
- Screenshot: `ui_v2.png`
