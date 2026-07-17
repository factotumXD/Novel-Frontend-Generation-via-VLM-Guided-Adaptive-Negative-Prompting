"""
Novel Frontend Generation via VLM-Guided Adaptive Negative Prompting
======================================

A closed-loop agentic system that forces the generation of novel, non-cliché
frontend user interfaces.

Pipeline (repeated N iterations):
    1. Generator Agent  -> produces a complete HTML page respecting bans.
    2. Headless Renderer -> mounts the HTML in Playwright, captures a PNG.
    3. VLM Critic Agent  -> audits the screenshot, extracts generic tropes.
    4. Adaptive Feedback -> appends those tropes as permanent negative
                            constraints for every subsequent iteration.

Both agents use OpenAI Structured Outputs via `client.beta.chat.completions.parse()`
so no regex / markdown-stripping / string parsing is ever required.

Usage:
    set OPENAI_API_KEY=...
    pip install openai playwright pydantic pillow
    python -m playwright install chromium
    python vlm_negative_prompting.py
"""

import asyncio
import base64
import io
import json
import os
from pathlib import Path
from typing import List, TypeVar

from openai import (
    APIConnectionError,
    APITimeoutError,
    AsyncOpenAI,
    InternalServerError,
    RateLimitError,
)
from playwright.async_api import async_playwright
from PIL import Image
from pydantic import BaseModel, ValidationError

# --------------------------------------------------------------------------- #
# Configuration                                                               #
# --------------------------------------------------------------------------- #
criticMODEL = "moonshotai/Kimi-K2.6:DashScope"          # shoulbe be a VLM
generatorMODEL = "moonshotai/Kimi-K2.6:DashScope"                      # LLM
base_url = 'https://api-inference.modelscope.cn/v1'
VIEWPORT_WIDTH = 1440
VIEWPORT_HEIGHT = 900
POST_LOAD_SLEEP = 1.5                 # seconds — guarantees Tailwind/CDNs settle
NUM_ITERATIONS = 3
GOTO_TIMEOUT_MS = 30_000
MAX_VISION_DIM = 2048               # OpenAI vision input size limit (per side)
MAX_RETRIES = 3                     # per-path retry count for transient errors
RETRY_BASE_DELAY = 1.5              # seconds; exponential-backoff base
DESIGN_TARGET = (
    "A modern landing page for an AI-powered project management tool called 'TaskFlow AI' that helps remote teams track their sprint cycles."
)

OUTPUT_DIR = Path(__file__).resolve().parent / "output"


# --------------------------------------------------------------------------- #
# Structured Output Schemas (Pydantic)                                        #
# --------------------------------------------------------------------------- #
class NegativeConstraints(BaseModel):
    """VLM Critic schema: a parsed list of design clichés to ban."""
    avoid_list: List[str]


class WebPageOutput(BaseModel):
    """Generator schema: a rationale + a complete, ready-to-render HTML file."""
    design_rationale: str
    html_code: str


# --------------------------------------------------------------------------- #
# Utilities                                                                   #
# --------------------------------------------------------------------------- #
def encode_png_to_base64(image_path: Path) -> str:
    """Autonomous base64 encoder: pipelines a local PNG into a vision payload.

    Full-page screenshots can be taller than the OpenAI vision input limit
    (2048px per side). The on-disk PNG is left untouched; an in-memory copy is
    proportionally downscaled so neither dimension exceeds MAX_VISION_DIM
    before being base64-encoded for the API call.
    """
    with Image.open(image_path) as img:
        img.load()
        w, h = img.size
        longest = max(w, h)
        if longest > MAX_VISION_DIM:
            scale = MAX_VISION_DIM / longest
            new_size = (max(1, round(w * scale)), max(1, round(h * scale)))
            img = img.resize(new_size, Image.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return base64.b64encode(buf.getvalue()).decode("utf-8")


# Exceptions worth retrying (transient transport / parse / server faults).
_RETRIABLE = (
    APIConnectionError,
    APITimeoutError,
    RateLimitError,
    InternalServerError,
    json.JSONDecodeError,
)
# Flat catch-all used by the fallback tiers. MUST stay a flat tuple — CPython's
# `except` clause does not recurse into nested tuples, so `(_RETRIABLE, X)`
# would raise "catching classes that do not inherit from BaseException".
_FALLBACK_CATCH = _RETRIABLE + (ValidationError, ValueError, TypeError)

T = TypeVar("T", bound=BaseModel)


def _extract_json_object(text: str) -> str:
    """Return the outermost {...} substring in text.

    Last-resort extraction for endpoints that ignore `response_format` and
    wrap JSON in prose / markdown fences. Pure bracket slicing — no regex,
    no markdown-fence stripping.
    """
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("no JSON object found in model content")
    return text[start:end + 1]


async def _structured_call(
    client: AsyncOpenAI,
    model: str,
    messages: List[dict],
    schema_cls: type[T],
) -> T:
    """Structured-output call with tiered fallbacks + exponential backoff.

    Tier 1 — OpenAI Structured Outputs (json_schema) via `beta.parse`.
    Tier 2 — JSON mode (`response_format={"type":"json_object"}`) + Pydantic.
    Tier 3 — Plain completion + best-effort JSON extraction + Pydantic.

    The tiered design survives OpenAI-compatible gateways (e.g. ModelScope)
    that return malformed bodies (`JSONDecodeError: Extra data`) or that reject
    `response_format` for certain models. No regex / markdown-fence stripping
    is used.
    """
    # --- Tier 1: structured outputs (json_schema) --------------------------- #
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = await client.beta.chat.completions.parse(
                model=model,
                messages=messages,
                response_format=schema_cls,
            )
            parsed = resp.choices[0].message.parsed if resp.choices else None
            if parsed is not None:
                return parsed
            raise ValueError("empty parsed payload")
        except _RETRIABLE as err:
            print(f"   [retry {attempt}/{MAX_RETRIES}] tier1 parse: "
                  f"{type(err).__name__}: {err}")
            if attempt < MAX_RETRIES:
                await asyncio.sleep(RETRY_BASE_DELAY * (2 ** (attempt - 1)))
        except Exception as err:  # unsupported / non-retriable -> next tier
            print(f"   [warn] tier1 parse unavailable ({type(err).__name__}); "
                  f"trying JSON mode")
            break

    # --- Tier 2: JSON mode + Pydantic validation ---------------------------- #
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = await client.chat.completions.create(
                model=model,
                messages=messages,
                response_format={"type": "json_object"},
            )
            choices = resp.choices or []
            if not choices:
                raise ValueError("response had no choices")
            content = choices[0].message.content or ""
            return schema_cls.model_validate_json(content)
        except _FALLBACK_CATCH as err:
            print(f"   [retry {attempt}/{MAX_RETRIES}] tier2 json-mode: "
                  f"{type(err).__name__}: {err}")
            if attempt < MAX_RETRIES:
                await asyncio.sleep(RETRY_BASE_DELAY * (2 ** (attempt - 1)))
            else:
                print("   [warn] tier2 exhausted; trying plain completion")
                break

    # --- Tier 3: plain completion + JSON extraction ------------------------- #
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = await client.chat.completions.create(
                model=model,
                messages=messages,
            )
            choices = resp.choices or []
            if not choices:
                raise ValueError("response had no choices")
            content = choices[0].message.content or ""
            return schema_cls.model_validate_json(_extract_json_object(content))
        except _FALLBACK_CATCH as err:
            print(f"   [retry {attempt}/{MAX_RETRIES}] tier3 plain: "
                  f"{type(err).__name__}: {err}")
            if attempt < MAX_RETRIES:
                await asyncio.sleep(RETRY_BASE_DELAY * (2 ** (attempt - 1)))
            else:
                raise
    raise RuntimeError("structured call exhausted all tiers")


# --------------------------------------------------------------------------- #
# Agent 1 — Generator                                                         #
# --------------------------------------------------------------------------- #
async def generator_agent(
    client: AsyncOpenAI,
    user_prompt: str,
    negative_constraints: List[str],
    iteration: int,
) -> WebPageOutput:
    system_prompt = (
        "You are a world-class frontend designer & engineer known for producing "
        "visually striking, unconventional interfaces that reject default SaaS "
        "aesthetics. You output a SINGLE self-contained HTML document.\n\n"
        "Hard requirements for every html_code field:\n"
        "  • Begin with <!DOCTYPE html>.\n"
        "  • Include Tailwind CSS via the official Play CDN "
        "(<script src='https://cdn.tailwindcss.com'></script>) in <head>.\n"
        "  • Load any Google Fonts / external assets via CDN in <head>.\n"
        "  • All markup, inline <style>, and <script> must live in this one file.\n"
        "  • Must render correctly in headless Chromium at 1440x900.\n"
        "  • Use semantic HTML; no build step, no imports, no external local files.\n\n"
        "You treat 'negative constraints' as hard creative bans. You never reproduce "
        "a banned trope — you invent a structurally different alternative."
    )

    user_content = f"DESIGN BRIEF:\n{user_prompt}\n\nIteration {iteration} of {NUM_ITERATIONS}.\n"

    if negative_constraints:
        user_content += "NEGATIVE CONSTRAINTS — these design patterns are PERMANENTLY BANNED:\n"
        for idx, c in enumerate(negative_constraints, 1):
            user_content += f"  {idx}. {c}\n"
        user_content += (
            "\nYou MUST NOT use ANY of the above. For each ban, deliberately choose a "
            "structurally different approach. Explain your circumvention strategy in "
            "design_rationale, then deliver the full HTML in html_code.\n"
        )
    else:
        user_content += (
            "This is the first iteration — no bans yet. Produce your most original, "
            "non-generic interpretation of the brief.\n"
        )

    user_content += (
        "\nThe html_code field must contain the COMPLETE document, ready to be written "
        "verbatim to a .html file and opened in a browser.\n\n"
        "Respond STRICTLY as a JSON object with this exact shape:\n"
        '  {"design_rationale": "<string>", "html_code": "<string>"}\n'
        "Do not wrap the JSON in markdown fences."
    )

    return await _structured_call(
        client,
        generatorMODEL,
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        WebPageOutput,
    )


# --------------------------------------------------------------------------- #
# Agent 2 — Headless Renderer                                                 #
# --------------------------------------------------------------------------- #
async def render_html_to_png(html_path: Path, png_path: Path) -> None:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": VIEWPORT_WIDTH, "height": VIEWPORT_HEIGHT},
            device_scale_factor=1,
        )
        page = await context.new_page()

        await page.goto(html_path.resolve().as_uri(), wait_until="load",
                        timeout=GOTO_TIMEOUT_MS)

        # Guarantee Tailwind JIT, webfonts, and any CDN assets finish fetching
        # before the screenshot triggers.
        await asyncio.sleep(POST_LOAD_SLEEP)

        await page.screenshot(path=str(png_path), full_page=True)

        await context.close()
        await browser.close()


# --------------------------------------------------------------------------- #
# Agent 3 — VLM Critic                                                        #
# --------------------------------------------------------------------------- #
async def vlm_critic_agent(
    client: AsyncOpenAI,
    screenshot_path: Path,
    iteration: int,
    user_prompt: str,
) -> NegativeConstraints:
    image_b64 = encode_png_to_base64(screenshot_path)

    system_prompt = (
        "You are a brutal, world-class design auditor. You analyze website "
        "screenshots and flag the most generic, boilerplate, overused SaaS/web "
        "layout tropes present in that specific render.\n\n"
        "Focus on STRUCTURAL and COMPOSITIONAL clichés — hero layouts, navigation "
        "forms, CTA placement, card grids, section ordering, footer patterns, "
        "whitespace usage, alignment defaults, type-scale hierarchies — not on "
        "color palettes in isolation.\n\n"
        "Return distinct tropes. Phrase each as a clear, behavioral, "
        "actionable ban, e.g. 'Avoid: 50/50 split hero with a left-aligned CTA'. "
        "Each ban must be specific enough to mechanically block the trope in a "
        "future generation."
    )

    user_content = (
        f"DESIGN TARGET:\n{user_prompt}\n\nBelow is the rendered screenshot of iteration {iteration}.\n"
        "Identify the top 3 generic / overused design tropes you observe.\n"
        "Respond STRICTLY as a JSON object with this exact shape:\n"
        '  {"avoid_list": ["<trope 1>", "<trope 2>", "<trope 3>"]}\n'
        "Do not wrap the JSON in markdown fences."
    )

    return await _structured_call(
        client,
        criticMODEL,
        [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_content},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{image_b64}",
                        },
                    },
                ],
            },
        ],
        NegativeConstraints,
    )


# --------------------------------------------------------------------------- #
# Transcript persistence                                                      #
# --------------------------------------------------------------------------- #
def save_conversation(
    iteration: int,
    user_prompt: str,
    constraints_in: List[str],
    rationale: str,
    new_avoids: List[str],
    html_path: Path,
    png_path: Path,
) -> Path:
    md_path = OUTPUT_DIR / f"conversation_v{iteration}.md"
    lines: List[str] = [
        f"# Iteration {iteration}",
        "",
        "## Design Target",
        "",
        user_prompt,
        "",
        "## Negative Constraints (Input to Generator)",
        "",
    ]
    if constraints_in:
        for i, c in enumerate(constraints_in, 1):
            lines.append(f"{i}. {c}")
    else:
        lines.append("_(none — first iteration)_")
    lines += [
        "",
        "## Generator Design Rationale",
        "",
        rationale,
        "",
        "## VLM Critic — Newly Banned Tropes",
        "",
    ]
    for i, c in enumerate(new_avoids, 1):
        lines.append(f"{i}. {c}")
    lines += [
        "",
        "## Artifacts",
        "",
        f"- HTML: `{html_path.name}`",
        f"- Screenshot: `{png_path.name}`",
        "",
    ]
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return md_path


# --------------------------------------------------------------------------- #
# Main closed loop                                                            #
# --------------------------------------------------------------------------- #
async def main() -> None:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY environment variable is not set. "
            "Export it before running this script."
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    client = AsyncOpenAI(base_url=base_url, api_key=api_key)

    user_prompt = DESIGN_TARGET
    negative_constraints: List[str] = []

    print("=== VLM-Guided Adaptive Negative Prompting ===")
    print(f"Design target: {user_prompt}")
    print(f"Iterations: {NUM_ITERATIONS}  Viewport: {VIEWPORT_WIDTH}x{VIEWPORT_HEIGHT}")
    print(f"Output dir: {OUTPUT_DIR}\n")

    for iteration in range(1, NUM_ITERATIONS + 1):
        print(f"--- Iteration {iteration}/{NUM_ITERATIONS} ---")

        # 1) Generator
        constraints_before = list(negative_constraints)
        print(f"[1/4] Generator agent "
              f"({len(constraints_before)} active bans)...")
        generated: WebPageOutput = await generator_agent(
            client, user_prompt, constraints_before, iteration
        )
        html_path = OUTPUT_DIR / f"ui_v{iteration}.html"
        html_path.write_text(generated.html_code, encoding="utf-8")
        print(f"      -> wrote {html_path.name}")

        # 2) Headless Renderer
        png_path = OUTPUT_DIR / f"ui_v{iteration}.png"
        print(f"[2/4] Headless renderer "
              f"(goto + {POST_LOAD_SLEEP}s settle)...")
        await render_html_to_png(html_path, png_path)
        print(f"      -> wrote {png_path.name}")

        # 3) VLM Critic
        print("[3/4] VLM critic auditing screenshot...")
        critic: NegativeConstraints = await vlm_critic_agent(
            client, png_path, iteration, user_prompt
        )
        new_avoids = list(critic.avoid_list)
        print(f"      -> {len(new_avoids)} new tropes flagged:")
        for a in new_avoids:
            print(f"         • {a}")

        # 4) Adaptive Feedback — permanent append
        print("[4/4] Appending bans to negative constraints pool...")
        negative_constraints.extend(new_avoids)

        md_path = save_conversation(
            iteration, user_prompt, constraints_before,
            generated.design_rationale, new_avoids, html_path, png_path,
        )
        print(f"      -> wrote {md_path.name}\n")

    print("=== Loop complete ===")
    print(f"Final negative constraint pool ({len(negative_constraints)} bans):")
    for i, c in enumerate(negative_constraints, 1):
        print(f"  {i}. {c}")


if __name__ == "__main__":
    asyncio.run(main())
