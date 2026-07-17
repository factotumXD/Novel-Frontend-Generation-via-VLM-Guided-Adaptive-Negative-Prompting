# Iteration 3

## Design Target

A restaurant menu UI.

## Negative Constraints (Input to Generator)

1. Dark mode with neon cyan/teal accent colors
2. Monospace 'hacker' or 'terminal' typography for UI labels
3. Glassmorphism / frosted glass card overlays with subtle glows
4. Minimalist cream/beige and brown earthy color palette with serif typography for 'authentic' Italian ambiance
5. Pill-shaped category filter tabs with one active filled state
6. Grid of white cards with subtle shadows for menu items, each featuring item name, price, and small descriptive tags

## Generator Design Rationale

To avoid all banned patterns, I chose a bold, high-contrast editorial / bistro aesthetic. Strategy by ban: 1) Instead of dark mode with neon cyan/teal, I use a warm charcoal background with a vivid vermillion (burnt orange) accent and soft parchment text, creating warmth without any neon. 2) Instead of monospace hacker typography, I pair a refined serif (Playfair Display) for headings with a clean geometric sans-serif (Inter) for UI labels and body text. 3) Instead of glassmorphism, I use solid, opaque panels with sharp edges and no glows—relying on color blocking and thin rules for hierarchy. 4) Instead of cream/beige and brown earthy tones with serifs for 'authentic' Italian, I deploy a sophisticated French bistro palette (charcoal, vermillion, parchment) with a modern editorial layout. 5) Instead of pill-shaped category tabs with a single filled active state, I use a vertical sidebar with rectangular category buttons and an active state indicated by a left border and background shift. 6) Instead of white cards with subtle shadows in a grid, I use horizontal menu rows with a top border separator, no cards, no shadows, and no white backgrounds—just clean typography and spacing on the charcoal background.

## VLM Critic — Newly Banned Tropes

1. Dark mode with coral/salmon accent color
2. Dotted leader lines between dish names and prices
3. All-caps tracking-widened small labels for dietary tags

## Artifacts

- HTML: `ui_v3.html`
- Screenshot: `ui_v3.png`
