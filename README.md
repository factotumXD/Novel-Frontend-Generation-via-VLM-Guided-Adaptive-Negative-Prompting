# Novel Frontend Generation via VLM-Guided Adaptive Negative Prompting

A single-file, async Python pipeline that runs a **closed-loop agentic system** to force the generation of novel, non-cliché frontend UIs. An LLM writes a page, a VLM audits the rendered screenshot, and the tropes it flags become **permanent negative constraints** for every subsequent iteration — so the design space keeps narrowing away from boilerplate SaaS layouts.

```
┌────────────┐   HTML   ┌────────────┐  PNG  ┌────────────┐  bans  ┌──────────────┐
│ Generator  │ ───────► │  Renderer  │ ─────►│ VLM Critic │ ─────►│  Constraints │
│   Agent    │          │ (Playwright)│       │   Agent    │       │  Pool (grows)│
└────────────┘ ◄────────────────────────────────────────────────── └──────────────┘
                       next iteration reads the accumulated bans
```

## Pipeline (per iteration)

1. **Generator Agent** — Accepts the design brief + the rolling list of *Negative Constraints*. Returns a complete, self-contained HTML document (Tailwind via CDN) plus a design rationale.
2. **Headless Renderer** — Mounts the HTML in headless Chromium (Playwright) at a 1440×900 desktop viewport, waits for Tailwind/fonts/CDNs to settle, and captures a full-page PNG.
3. **VLM Critic Agent** — Receives the screenshot (base64) and identifies the top generic, boilerplate, overused layout tropes present in *that specific render*.
4. **Adaptive Feedback** — Those tropes are appended to the constraint pool and permanently banned from all future iterations.

## Installation

```bash
pip install openai playwright pydantic pillow
python -m playwright install chromium
```

## Usage

```bash
# Windows
set OPENAI_API_KEY=...
# macOS / Linux
export OPENAI_API_KEY=...

python vlm_negative_prompting.py
```

The script reads the API key from `os.environ.get("OPENAI_API_KEY")`. If you're targeting a non-OpenAI endpoint (e.g. ModelScope), set `OPENAI_BASE_URL` as well, or edit `base_url` directly in the file.

## Configuration

All knobs live at the top of [`vlm_negative_prompting.py`](vlm_negative_prompting.py):

| Constant | Default | Purpose |
|----------|---------|---------|
| `generatorMODEL` | `moonshotai/Kimi-K2.6:DashScope` | Text LLM that writes the page |
| `criticMODEL` | `moonshotai/Kimi-K2.6:DashScope` | VLM that audits the screenshot |
| `base_url` | `https://api-inference.modelscope.cn/v1` | OpenAI-compatible endpoint |
| `VIEWPORT_WIDTH` / `VIEWPORT_HEIGHT` | 1440 / 900 | Desktop render size |
| `POST_LOAD_SLEEP` | 1.5 s | Guarantees Tailwind/CDNs settle before snapshot |
| `NUM_ITERATIONS` | 3 | Loop count |
| `MAX_VISION_DIM` | 2048 | Downscale limit for vision payloads (see below) |
| `MAX_RETRIES` / `RETRY_BASE_DELAY` | 3 / 1.5 s | Per-tier retry behavior |
| `DESIGN_TARGET` | TaskFlow AI landing page | The brief fed to the generator |

> The critic model **must** be a vision-language model. The generator can be any chat LLM. Swap in any OpenAI-compatible endpoint/model as needed.

## Structured Outputs

Both agents are typed with Pydantic and routed through a resilient helper, `_structured_call`:

- [`NegativeConstraints`](vlm_negative_prompting.py#L68) — `avoid_list: list[str]`
- [`WebPageOutput`](vlm_negative_prompting.py#L73) — `design_rationale: str`, `html_code: str`

`_structured_call` uses a **tiered fallback** so the script keeps working on OpenAI-compatible gateways that mishandle structured outputs:

| Tier | Strategy | When it's used |
|------|----------|----------------|
| 1 | `beta.chat.completions.parse()` with `json_schema` (strict) | Native OpenAI / well-behaved gateways |
| 2 | `chat.completions.create()` with `response_format={"type":"json_object"}` + Pydantic validation | Gateway rejects `json_schema` |
| 3 | Plain completion + outermost-`{}` JSON extraction + Pydantic validation | Gateway rejects `response_format` entirely |

Each tier retries transient errors (`APIConnectionError`, `APITimeoutError`, `RateLimitError`, `InternalServerError`, `JSONDecodeError`, `ValidationError`) with exponential backoff. **No regex, markdown-fence stripping, or manual string replacement** is used in tiers 1–2; tier 3 uses pure bracket slicing as a last resort.

## Output

All artifacts are written to `./output/` (created automatically), indexed by iteration:

| File | Contents |
|------|----------|
| `ui_v{N}.html` | The generated, self-contained HTML document |
| `ui_v{N}.png` | Full-page desktop screenshot at full resolution |
| `conversation_v{N}.md` | Transcript: brief, input bans, rationale, new bans, artifact links |

Final console output prints the accumulated negative-constraint pool.

## Design Notes

- **Vision input limit** — Full-page screenshots can exceed the 2048×2048 vision input limit. `encode_png_to_base64` opens the PNG with Pillow and proportionally downscales an **in-memory copy** (LANCZOS) so neither side exceeds `MAX_VISION_DIM`. The on-disk PNG stays at full resolution; only the VLM payload is shrunk.
- **Robust IO** — Files are written with explicit UTF-8 encoding; the base64 encoder is self-contained.
- **Async throughout** — The pipeline is `asyncio`-native; the renderer shares a single event loop with the API calls.

## Troubleshooting

- **`JSONDecodeError: Extra data`** — The gateway returned a malformed body for `json_schema`. `_structured_call` will automatically fall through tiers 1 → 2 → 3. If all tiers fail, switch the offending model to one that supports `response_format`.
- **`input size exceed limit 2048x2048`** — Already handled by the in-memory downscale. If it recurs, lower `MAX_VISION_DIM`.
- **`response had no choices`** — The gateway accepted the request but returned an empty body; the tiered fallback retries, then escalates to the next tier.
- **Tailwind not applied in screenshot** — Increase `POST_LOAD_SLEEP` (the Play CDN compiles classes asynchronously after `load`).

