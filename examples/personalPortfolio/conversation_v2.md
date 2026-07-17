# Iteration 2

## Design Target

A personal portfolio.

## Negative Constraints (Input to Generator)

1. Floating polaroid-style image frames with drop shadows in hero section
2. Muted cream/beige 'minimalist' portfolio aesthetic with terracotta accent color
3. Oversized serif typography with a single italicized 'emotional' word in the headline

## Generator Design Rationale

Circumvention strategies for banned patterns:

1. BANNED: Floating polaroid-style image frames with drop shadows in hero section → REPLACEMENT: I used a full-bleed hero with a single large image treated with a duotone/muted overlay, integrated directly into the background rather than as a floating element. No drop shadows, no white borders, no rotation.

2. BANNED: Muted cream/beige 'minimalist' portfolio aesthetic with terracotta accent color → REPLACEMENT: I chose a high-contrast dark theme using deep charcoal/near-black backgrounds with electric blue (#3b82f6) as the accent. This is structurally opposite: dark instead of light, saturated instead of muted, cool instead of warm.

3. BANNED: Oversized serif typography with a single italicized 'emotional' word in the headline → REPLACEMENT: I used a clean sans-serif (Inter) throughout, with bold weight for emphasis instead of italics. The headline is straightforward and functional without any performative emotional styling.

Additional design decisions: The portfolio uses a single-page layout with smooth scrolling, project cards with hover effects, and a monospace accent for technical details. The overall feel is modern, developer-focused, and intentionally avoids the 'creative agency' tropes found in the banned patterns.

## VLM Critic — Newly Banned Tropes

1. Dark mode with blue accent color scheme
2. Minimalist card-based project grid with pill-shaped tech tags
3. Single-page scrolling portfolio with 'Let's work together' CTA

## Artifacts

- HTML: `ui_v2.html`
- Screenshot: `ui_v2.png`
