#!/usr/bin/env python3
"""
render_deck.py — Compilador declarativo de presentaciones (.yaml / .json → .pptx).

Soporta temas extraídos en `themes/*.yaml`, rutas a ficheros de tema propios y
sobrescritura inline mediante el bloque `style:` del YAML de la presentación.

Uso:
  uv run python render_deck.py examples/catalogo_completo_demo.yaml
  uv run python render_deck.py examples/catalogo_completo_demo.yaml --theme corporate_navy
  uv run python render_deck.py examples/catalogo_completo_demo.yaml --theme editorial_warm
  uv run python render_deck.py mi_charla.yaml --theme ruta/a/mi_tema.yaml -o salida.pptx
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import yaml
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from deck_validator import validate_spec
from slide_kit import (
    CONTENT_W_IN,
    MARGIN_X_IN,
    BlockDef,
    SlideDeck,
    list_available_themes,
)


def load_spec(path: Path) -> dict[str, Any]:
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(raw)
    return yaml.safe_load(raw)


def _resolve_block_idx(slide_cfg: dict[str, Any], blocks: list[BlockDef]) -> int | None:
    if not blocks or slide_cfg.get("show_blocks") is False:
        return None
    raw_blk = slide_cfg.get("block")
    if raw_blk is None:
        return None
    if isinstance(raw_blk, int):
        idx = raw_blk - 1
        return idx if 0 <= idx < len(blocks) else None
    raw_str = str(raw_blk).strip()
    for i, b in enumerate(blocks):
        if b.code == raw_str:
            return i
    if raw_str.isdigit():
        idx = int(raw_str) - 1
        return idx if 0 <= idx < len(blocks) else None
    return None


def _draw_optional_callout(deck: SlideDeck, slide, slide_cfg: dict[str, Any]) -> bool:
    callout = slide_cfg.get("callout")
    if not callout:
        return False
    tone = callout.get("tone", "amber")
    deck.add_callout_bar(
        slide,
        badge_text=str(callout.get("tag", "CLAVE")),
        message=str(callout.get("text", "")),
        accent_color=deck.tone_color(tone),
        soft_fill=deck.tone_soft(tone),
    )
    return True


def render_spec_to_pptx(
    spec: dict[str, Any],
    output_path: Path,
    base_dir: Path,
    theme_override: str | None = None,
    pip_override: bool | None = None,
) -> Path:
    meta = spec.get("meta", {})
    style_overrides = spec.get("style") if isinstance(spec.get("style"), dict) else None

    raw_blocks = spec.get("blocks") or []
    blocks = [
        BlockDef(
            code=str(b.get("code", f"{i + 1:02d}")),
            period=str(b.get("period", "")),
            short_title=str(b.get("title", "")),
            summary=[str(x) for x in (b.get("summary") or [])],
        )
        for i, b in enumerate(raw_blocks)
    ]

    theme_ref = theme_override or str(meta.get("theme", "dark"))
    reserve_pip = pip_override if pip_override is not None else bool(meta.get("reserve_pip", False))

    deck = SlideDeck(
        title=str(meta.get("title", "Presentación")),
        subtitle=str(meta.get("subtitle", "")),
        author=str(meta.get("author", "Equipo")),
        footer_label=str(meta.get("footer", meta.get("title", ""))),
        blocks=blocks,
        theme=theme_ref,
        style_overrides=style_overrides,
        search_dirs=[base_dir, Path.cwd()],
        reserve_pip=reserve_pip,
    )
    t = deck.theme

    for s_cfg in spec.get("slides", []):
        if s_cfg.get("enabled", True) is False:
            continue
        layout = str(s_cfg.get("layout", "columns")).lower().strip()
        notes = str(s_cfg.get("notes", ""))

        if layout == "cover_roadmap":
            trans = s_cfg.get("transversal") or {}
            deck.add_cover_roadmap_slide(
                kicker=str(s_cfg.get("kicker", "HOJA DE RUTA")),
                transversal_badge=str(trans.get("badge", "")),
                transversal_steps=[str(x) for x in (trans.get("steps") or [])],
                notes=notes,
            )
            continue

        if layout == "cover_hero":
            deck.add_cover_hero_slide(
                kicker=str(s_cfg.get("kicker", "")),
                tags=[str(x) for x in (s_cfg.get("tags") or [])],
                stats=s_cfg.get("stats") or [],
                notes=notes,
            )
            continue

        if layout == "section_divider":
            deck.add_section_divider_slide(
                number_label=str(s_cfg.get("number", "01")),
                kicker=str(s_cfg.get("kicker", "")),
                title=str(s_cfg.get("title", "")),
                subtitle=str(s_cfg.get("subtitle", "")),
                tags=[str(x) for x in (s_cfg.get("tags") or [])],
                accent_color=deck.tone_color(s_cfg.get("tone")),
                notes=notes,
            )
            continue

        blk_idx = _resolve_block_idx(s_cfg, blocks)
        show_blocks = s_cfg.get("show_blocks")
        slide = deck.add_content_slide(
            active_block_idx=blk_idx,
            kicker=str(s_cfg.get("kicker", "")),
            title=str(s_cfg.get("title", "")),
            subtitle=str(s_cfg.get("subtitle", "")),
            notes=notes,
            show_blocks=show_blocks,
        )

        has_callout = bool(s_cfg.get("callout"))
        body_top = deck.last_body_top
        body_bottom = 5.92 if has_callout else 6.82
        body_h = max(1.8, body_bottom - body_top)

        if layout == "columns":
            cards = s_cfg.get("cards") or []
            n = max(1, len(cards))
            gap = 0.24 if n <= 2 else 0.20
            cw = (CONTENT_W_IN - gap * (n - 1)) / n
            for i, c in enumerate(cards):
                deck.add_card(
                    slide,
                    MARGIN_X_IN + i * (cw + gap),
                    body_top,
                    cw,
                    body_h,
                    title=str(c.get("title", "")),
                    badge=str(c.get("badge", "")),
                    bullets=c.get("bullets") or [],
                    accent_color=deck.tone_color(c.get("tone")),
                    bullet_font_size=float(c.get("font_size", 11.2 if n <= 3 else 10.2)),
                )

        elif layout == "grid":
            cards = s_cfg.get("cards") or []
            cols = int(s_cfg.get("cols", 2))
            rows = max(1, math.ceil(len(cards) / cols))
            gx = 0.22
            gy = 0.18
            cw = (CONTENT_W_IN - gx * (cols - 1)) / cols
            ch = (body_h - gy * (rows - 1)) / rows
            for idx, c in enumerate(cards):
                r = idx // cols
                col = idx % cols
                deck.add_card(
                    slide,
                    MARGIN_X_IN + col * (cw + gx),
                    body_top + r * (ch + gy),
                    cw,
                    ch,
                    title=str(c.get("title", "")),
                    badge=str(c.get("badge", "")),
                    bullets=c.get("bullets") or [],
                    accent_color=deck.tone_color(c.get("tone")),
                    bullet_font_size=float(c.get("font_size", 10.8)),
                )

        elif layout == "kpis_and_cards":
            stats = s_cfg.get("stats") or []
            cards = s_cfg.get("cards") or []
            kpi_h = 1.26
            if stats:
                ns = len(stats)
                sgap = 0.18
                sw = (CONTENT_W_IN - sgap * (ns - 1)) / ns
                for i, st in enumerate(stats):
                    deck.add_stat_box(
                        slide,
                        MARGIN_X_IN + i * (sw + sgap),
                        body_top,
                        sw,
                        kpi_h,
                        kicker=str(st.get("kicker", "")),
                        value=str(st.get("value", "")),
                        caption=str(st.get("caption", "")),
                        accent_color=deck.tone_color(st.get("tone")),
                        value_font_size=float(st.get("font_size", 19.5)),
                    )
            if cards:
                cy = body_top + (kpi_h + 0.18 if stats else 0.0)
                ch = max(1.4, body_bottom - cy)
                nc = len(cards)
                cgap = 0.24
                cw = (CONTENT_W_IN - cgap * (nc - 1)) / nc
                for i, c in enumerate(cards):
                    deck.add_card(
                        slide,
                        MARGIN_X_IN + i * (cw + cgap),
                        cy,
                        cw,
                        ch,
                        title=str(c.get("title", "")),
                        badge=str(c.get("badge", "")),
                        bullets=c.get("bullets") or [],
                        accent_color=deck.tone_color(c.get("tone")),
                        bullet_font_size=float(c.get("font_size", 10.8)),
                    )

        elif layout == "flow_steps":
            cards = s_cfg.get("cards") or []
            n = max(1, len(cards))
            arrow_slot = 0.42
            cw = (CONTENT_W_IN - arrow_slot * (n - 1)) / n
            for i, c in enumerate(cards):
                cx = MARGIN_X_IN + i * (cw + arrow_slot)
                tone_c = deck.tone_color(c.get("tone"))
                deck.add_card(
                    slide,
                    cx,
                    body_top,
                    cw,
                    body_h,
                    title=str(c.get("title", "")),
                    badge=str(c.get("badge", "")),
                    bullets=c.get("bullets") or [],
                    accent_color=tone_c,
                    bullet_font_size=float(c.get("font_size", 10.5)),
                )
                if i < n - 1:
                    next_tone = deck.tone_color(cards[i + 1].get("tone"))
                    deck.add_arrow(
                        slide,
                        cx + cw + 0.07,
                        body_top + body_h / 2 - 0.13,
                        0.28,
                        0.26,
                        fill_color=next_tone,
                    )

        elif layout == "hub_convergence":
            origins = (s_cfg.get("origins") or [])[:2]
            hub = s_cfg.get("hub") or {}
            target = s_cfg.get("target") or {}

            left_w = 3.35
            mid_w = 3.55
            right_w = CONTENT_W_IN - left_w - mid_w - (2 * 0.46)

            if origins:
                oh = (body_h - 0.18 * (len(origins) - 1)) / len(origins)
                for idx, org in enumerate(origins):
                    oy = body_top + idx * (oh + 0.18)
                    oc = deck.tone_color(org.get("tone"))
                    deck.add_card(
                        slide,
                        MARGIN_X_IN,
                        oy,
                        left_w,
                        oh,
                        title=str(org.get("title", "")),
                        badge=str(org.get("badge", "")),
                        bullets=org.get("bullets") or [],
                        accent_color=oc,
                        bullet_font_size=10.2,
                        title_font_size=13.0,
                    )
                    deck.add_arrow(
                        slide,
                        MARGIN_X_IN + left_w + 0.08,
                        oy + oh / 2 - 0.12,
                        0.30,
                        0.24,
                        fill_color=oc,
                    )

            mid_x = MARGIN_X_IN + left_w + 0.46
            hub_tone = deck.tone_color(hub.get("tone", "amber"))
            deck.add_box(
                slide,
                mid_x,
                body_top,
                mid_w,
                body_h,
                fill_color=t.surface_alt,
                border_color=hub_tone,
                border_pt=max(1.4, t.border_pt * 1.5),
            )
            deck.add_pill(
                slide,
                mid_x + 0.22,
                body_top + 0.22,
                mid_w - 0.44,
                0.52,
                str(hub.get("top_pill", "NODO CENTRAL")),
                fill_color=hub_tone,
                font_size=10.2,
                font_name=t.font_mono,
            )
            deck.add_text(
                slide,
                mid_x + 0.22,
                body_top + 0.84,
                mid_w - 0.44,
                0.38,
                str(hub.get("connector_label", "⇅  Relación directa")),
                font_size=11.0,
                color=hub_tone,
                bold=True,
                align=PP_ALIGN.CENTER,
                valign=MSO_ANCHOR.MIDDLE,
            )
            deck.add_pill(
                slide,
                mid_x + 0.22,
                body_top + 1.28,
                mid_w - 0.44,
                0.50,
                str(hub.get("bottom_pill", "ACUERDO")),
                fill_color=t.surface,
                text_color=t.text,
                border_color=t.accent,
                font_size=9.8,
                font_name=t.font_mono,
            )
            deck.add_text(
                slide,
                mid_x + 0.22,
                body_top + 1.92,
                mid_w - 0.44,
                max(0.5, body_h - 2.05),
                str(hub.get("description", "")),
                font_size=10.5,
                color=t.muted,
                align=PP_ALIGN.CENTER,
            )

            deck.add_arrow(
                slide,
                mid_x + mid_w + 0.08,
                body_top + body_h / 2 - 0.14,
                0.30,
                0.28,
                fill_color=hub_tone,
            )

            right_x = mid_x + mid_w + 0.46
            deck.add_card(
                slide,
                right_x,
                body_top,
                right_w,
                body_h,
                title=str(target.get("title", "")),
                badge=str(target.get("badge", "")),
                bullets=target.get("bullets") or [],
                accent_color=deck.tone_color(target.get("tone", "emerald")),
                bullet_font_size=10.5,
                title_font_size=13.5,
            )

        elif layout == "comparison_table":
            tbl = s_cfg.get("table") or {}
            hl_col = tbl.get("highlight_col")
            deck.add_styled_table(
                slide,
                MARGIN_X_IN,
                body_top,
                CONTENT_W_IN,
                body_h,
                headers=[str(h) for h in (tbl.get("headers") or [])],
                rows=tbl.get("rows") or [],
                highlight_col=int(hl_col) if hl_col is not None else None,
                accent_color=deck.tone_color(tbl.get("tone", "cyan")),
            )

        elif layout == "chart_and_cards":
            ch_cfg = s_cfg.get("chart") or {}
            cards = s_cfg.get("cards") or []
            chart_w = CONTENT_W_IN * (0.56 if cards else 1.0)
            deck.add_native_chart(
                slide,
                MARGIN_X_IN,
                body_top,
                chart_w,
                body_h,
                chart_type=str(ch_cfg.get("type", "column")),
                categories=[str(c) for c in (ch_cfg.get("categories") or [])],
                series_list=ch_cfg.get("series") or [],
                title=str(ch_cfg.get("title", "")),
                badge=str(ch_cfg.get("badge", "")),
                accent_color=deck.tone_color(ch_cfg.get("tone", "cyan")),
            )
            if cards:
                rx = MARGIN_X_IN + chart_w + 0.24
                rw = CONTENT_W_IN - chart_w - 0.24
                ch_card = (body_h - 0.18 * (len(cards) - 1)) / len(cards)
                for i, c in enumerate(cards):
                    deck.add_card(
                        slide,
                        rx,
                        body_top + i * (ch_card + 0.18),
                        rw,
                        ch_card,
                        title=str(c.get("title", "")),
                        badge=str(c.get("badge", "")),
                        bullets=c.get("bullets") or [],
                        accent_color=deck.tone_color(c.get("tone")),
                        bullet_font_size=10.5,
                    )

        elif layout == "code_and_cards":
            code_cfg = s_cfg.get("code") or {}
            cards = s_cfg.get("cards") or []
            code_w = CONTENT_W_IN * (0.56 if cards else 1.0)
            deck.add_code_window(
                slide,
                MARGIN_X_IN,
                body_top,
                code_w,
                body_h,
                code=str(code_cfg.get("snippet", "")),
                filename=str(code_cfg.get("filename", "main.go")),
                highlight_lines=[int(n) for n in (code_cfg.get("highlight_lines") or [])],
                font_size=float(code_cfg.get("font_size", 10.0)),
            )
            if cards:
                rx = MARGIN_X_IN + code_w + 0.24
                rw = CONTENT_W_IN - code_w - 0.24
                ch_card = (body_h - 0.18 * (len(cards) - 1)) / len(cards)
                for i, c in enumerate(cards):
                    deck.add_card(
                        slide,
                        rx,
                        body_top + i * (ch_card + 0.18),
                        rw,
                        ch_card,
                        title=str(c.get("title", "")),
                        badge=str(c.get("badge", "")),
                        bullets=c.get("bullets") or [],
                        accent_color=deck.tone_color(c.get("tone")),
                        bullet_font_size=10.5,
                    )

        elif layout == "timeline":
            deck.add_timeline(
                slide,
                MARGIN_X_IN,
                body_top,
                CONTENT_W_IN,
                body_h,
                milestones=s_cfg.get("milestones") or [],
            )

        elif layout == "image_and_cards":
            img_cfg = s_cfg.get("image") or {}
            cards = s_cfg.get("cards") or []
            raw_img_path = Path(str(img_cfg.get("path", "")))
            img_path = raw_img_path if raw_img_path.is_absolute() else (base_dir / raw_img_path)

            side = str(img_cfg.get("side", "left")).lower()
            img_w = CONTENT_W_IN * (float(img_cfg.get("width_ratio", 0.50)) if cards else 1.0)
            cards_w = CONTENT_W_IN - img_w - 0.24

            ix = MARGIN_X_IN if side == "left" else (MARGIN_X_IN + cards_w + 0.24)
            cx = (MARGIN_X_IN + img_w + 0.24) if side == "left" else MARGIN_X_IN

            deck.add_image_panel(
                slide,
                ix,
                body_top,
                img_w,
                body_h,
                image_path=img_path,
                caption=str(img_cfg.get("caption", "")),
                accent_color=deck.tone_color(img_cfg.get("tone", "cyan")),
            )
            if cards:
                ch_card = (body_h - 0.18 * (len(cards) - 1)) / len(cards)
                for i, c in enumerate(cards):
                    deck.add_card(
                        slide,
                        cx,
                        body_top + i * (ch_card + 0.18),
                        cards_w,
                        ch_card,
                        title=str(c.get("title", "")),
                        badge=str(c.get("badge", "")),
                        bullets=c.get("bullets") or [],
                        accent_color=deck.tone_color(c.get("tone")),
                        bullet_font_size=10.5,
                    )

        _draw_optional_callout(deck, slide, s_cfg)

    return deck.save(output_path)


def main() -> None:
    avail = ", ".join(list_available_themes())
    parser = argparse.ArgumentParser(
        description="Renderiza una presentación .pptx a partir de un fichero .yaml o .json."
    )
    parser.add_argument("spec_file", nargs="?", help="Ruta al fichero .yaml o .json de la presentación.")
    parser.add_argument(
        "--theme",
        default="",
        help=(
            f"Nombre de tema en themes/ ({avail}), 'both' (dark+light) o ruta a un fichero .yaml de tema."
        ),
    )
    parser.add_argument(
        "--list-themes",
        action="store_true",
        help="Lista los temas disponibles en themes/ y termina.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="",
        help="Ruta del .pptx de salida.",
    )
    parser.add_argument(
        "--pip",
        action="store_true",
        help="Fuerza reserva del recuadro LIVE CAM // PIP en esquina inferior derecha.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Valida límites de texto y tamaños de fuente sin generar el .pptx.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Detiene la generación si se detectan avisos de límites o desborde.",
    )
    parser.add_argument(
        "--no-validate",
        action="store_true",
        help="Omite la validación previa antes de renderizar.",
    )
    parser.add_argument(
        "--limits",
        default="",
        help="Ruta a un fichero limits.yaml personalizado.",
    )
    args = parser.parse_args()

    if args.list_themes:
        print("Temas disponibles en themes/:")
        for name in list_available_themes():
            print(f"  - {name}")
        return

    if not args.spec_file:
        parser.error("debes indicar el fichero spec_file (.yaml o .json) o usar --list-themes.")

    spec_path = Path(args.spec_file).resolve()
    spec = load_spec(spec_path)
    base_dir = spec_path.parent
    stem = spec_path.stem

    if not args.no_validate or args.check:
        limits_file = Path(args.limits).resolve() if args.limits else None
        issues = validate_spec(spec, limits_path=limits_file)
        if issues:
            print(f"Validación previa de {spec_path.name}: {len(issues)} aviso(s):")
            for iss in issues:
                print(iss.format_line())
        else:
            print(f"Validación previa de {spec_path.name}: OK (0 avisos).")

        if args.check:
            sys.exit(1 if (args.strict and issues) else 0)
        if args.strict and issues:
            print("Abortado por --strict.", file=sys.stderr)
            sys.exit(1)

    chosen_theme = args.theme or str(spec.get("meta", {}).get("theme", "dark")).strip()
    pip_override = True if args.pip else None

    if chosen_theme.lower() == "both":
        out_dir = Path(args.output).parent if args.output else Path.cwd()
        p_dark = render_spec_to_pptx(
            spec, out_dir / f"{stem}.pptx", base_dir, theme_override="dark", pip_override=pip_override
        )
        p_light = render_spec_to_pptx(
            spec, out_dir / f"{stem}_claro.pptx", base_dir, theme_override="light", pip_override=pip_override
        )
        print(f"Generado (dark):  {p_dark}")
        print(f"Generado (light): {p_light}")
    else:
        theme_tag = Path(chosen_theme).stem
        suffix = "" if theme_tag == "dark" else f"_{theme_tag}"
        default_out = Path.cwd() / f"{stem}{suffix}.pptx"
        out_path = Path(args.output) if args.output else default_out
        saved = render_spec_to_pptx(
            spec, out_path, base_dir, theme_override=chosen_theme, pip_override=pip_override
        )
        print(f"Generado ({theme_tag}): {saved}")


if __name__ == "__main__":
    main()
