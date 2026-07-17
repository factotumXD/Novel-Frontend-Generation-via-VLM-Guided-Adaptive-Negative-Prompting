# Iteration 3

## Design Target

A dashboard landing page for a decentralized asset tracking application called 'ChainLens'.

## Negative Constraints (Input to Generator)

1. Abstract network node / constellation background pattern
2. Generic hero headline with vague inspirational claim ('See the unseen. Track everything.')
3. Standard 4-column KPI stat cards with icon + metric + progress bar layout
4. Dark mode with neon green accent colors
5. Monospace font for all data/numbers to feel 'technical'
6. Glowing status dots and pill-shaped chain badges

## Generator Design Rationale

To satisfy all six negative constraints, I made the following structural choices: 1) Instead of an abstract node/constellation background, I used a soft, organic, radial gradient mesh with subtle CSS animation to evoke depth without network clichés. 2) The hero headline was replaced with a functional, tool-forward statement focused on the user's immediate next step ('Sync your wallets to start tracking'). 3) Instead of standard 4-column KPI cards, I designed a single unified 'Portfolio Pulse' panel with a horizontal bar chart and a list of recent transactions, removing isolated stat cards and progress bars entirely. 4) I used a warm, light-mode palette with deep indigo and terracotta accents, completely avoiding dark mode and neon green. 5) I used a clean sans-serif typeface (Inter) for all text, including numbers, avoiding the overused monospace 'hacker' aesthetic. 6) Status indicators were replaced with simple, solid-color text labels and small chevron arrows, eliminating glowing dots and pill badges. The overall layout is a clean, airy dashboard with a sidebar, a top utility bar, and a main content area focused on actionable data visualization.

## VLM Critic — Newly Banned Tropes

1. Generic purple/indigo gradient SaaS sidebar with rounded nav items
2. Dashboard hero card with 'Connect Wallet' CTA and 'View Demo' secondary button
3. Metric cards with large bold dollar amounts and small percentage badges

## Artifacts

- HTML: `ui_v3.html`
- Screenshot: `ui_v3.png`
