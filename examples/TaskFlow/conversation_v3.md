# Iteration 3

## Design Target

A modern landing page for an AI-powered project management tool called 'TaskFlow AI' that helps remote teams track their sprint cycles.

## Negative Constraints (Input to Generator)

1. Dark mode with neon cyan/teal accent colors
2. Floating particle/network background animation
3. Giant bold headline with gradient text effect
4. Generic hero section with two side-by-side CTAs (primary dark + secondary light)
5. Floating SaaS dashboard UI mockup with soft shadow and rounded corners
6. Dark gradient CTA footer with centered headline and dual buttons

## Generator Design Rationale

Circumvention strategies for each banned pattern:

1. Dark mode with neon cyan/teal → Instead using a warm, light-dominant palette with terracotta and soft amber accents. The background is off-white (#FDF8F3), and the accent is a muted burnt orange (#C84A2E) rather than any neon or cool tone. This creates a human, approachable feel rather than a cold tech aesthetic.

2. Floating particle/network background → Replaced with a subtle, static organic blob shape using CSS border-radius and soft opacity. It sits behind the hero as a decorative element but does not animate or resemble particles/networks. It adds depth without distraction.

3. Giant bold headline with gradient text → Using a refined serif typeface (Playfair Display) for the headline in solid dark color (#1A1A1A), sized prominently but not grotesquely large. No gradient fill; the emphasis comes from typography contrast and a delicate underline decoration.

4. Generic hero with two side-by-side CTAs → Instead using a single primary CTA in the hero, paired with a trust indicator (star rating + user avatars) below it. The secondary action is deferred to the navigation bar. This avoids the cliché button pairing.

5. Floating SaaS dashboard mockup → Replaced with a clean, flat illustration of a kanban board using CSS Grid and styled divs. It sits inline with the content, not floating with heavy shadows. The corners are slightly rounded (8px) but not excessively, and the shadow is minimal and sharp rather than soft/blurred.

6. Dark gradient CTA footer → Using a warm, solid color block (terracotta) with a pattern of faint white geometric lines. The CTA is a single email capture form rather than dual buttons, and the overall tone is inviting rather than corporate-dark.

## VLM Critic — Newly Banned Tropes

1. Generic hero section with product screenshot floating on right
2. Big-number social proof/statistics bar
3. Centered single-quote testimonial with headshot and role

## Artifacts

- HTML: `ui_v3.html`
- Screenshot: `ui_v3.png`
