# Iteration 1

## Design Target

A modern landing page for an AI-powered project management tool called 'TaskFlow AI' that helps remote teams track their sprint cycles.

## Negative Constraints (Input to Generator)

_(none — first iteration)_

## Generator Design Rationale

I chose to interpret 'TaskFlow AI' as a living, breathing organism rather than a static SaaS product. The landing page is designed as a single-page immersive experience that mirrors the sprint cycle itself—continuous, flowing, and alive. The visual metaphor is a 'neural river': streams of data particles that represent tasks moving through sprint stages. I avoided all generic SaaS tropes (no hero image of people in a meeting, no 3-column feature grid, no generic gradient blobs). Instead, the design uses a dark, obsidian canvas with electric cyan and amber accents, evoking a command-center aesthetic. The hero features a real-time particle simulation built with HTML5 Canvas, where each dot is a task moving from 'Backlog' to 'Done'. The page scrolls through phases: Pulse (hero), Flow (how it works), Cortex (AI features), and Orbit (team dynamics). Typography uses a monospace-meets-sans hybrid (Space Grotesk + JetBrains Mono) to feel technical yet human. No external images are used—everything is procedural or typographic, ensuring zero dependencies and instant load. Intersection Observer drives scroll-triggered animations, keeping it lightweight. The result feels like a tool built by engineers, for engineers—precise, alive, and unmistakably original.

## VLM Critic — Newly Banned Tropes

1. Dark mode with neon cyan/teal accent colors
2. Floating particle/network background animation
3. Giant bold headline with gradient text effect

## Artifacts

- HTML: `ui_v1.html`
- Screenshot: `ui_v1.png`
