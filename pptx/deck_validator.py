#!/usr/bin/env python3
"""
deck_validator.py — Validación previa de límites de texto, tamaños de fuente y
ajuste geométrico por caja antes de renderizar un .pptx.

Comprueba:
  1. Límites explícitos de caracteres y elementos definidos en `limits.yaml`
     (y sobrescritos opcionalmente en la sección `limits:` del propio deck YAML).
  2. Rangos recomendados de `font_size` (mínimo/máximo legible).
  3. Ajuste físico estimado (envoltorio de líneas en pulgadas) usando el ancho,
     alto y `font_size` reales que tendrá cada tarjeta, KPI, tabla o bloque de código.
"""

from __future__ import annotations

import copy
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from slide_kit import CONTENT_W_IN


DEFAULT_LIMITS_PATH = Path(__file__).resolve().parent / "limits.yaml"


@dataclass(frozen=True)
class ValidationIssue:
    severity: str       # "WARN" | "ERROR"
    slide_num: int      # 0 para global (meta/blocks)
    layout: str
    target: str
    message: str
    suggestion: str = ""

    def format_line(self) -> str:
        loc = "GLOBAL" if self.slide_num == 0 else f"Slide {self.slide_num:02d} ({self.layout})"
        icon = "✖" if self.severity == "ERROR" else "⚠"
        out = f"  {icon} [{loc}] {self.target}: {self.message}"
        if self.suggestion:
            out += f" → {self.suggestion}"
        return out


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    out = copy.deepcopy(base)
    for k, v in (override or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def load_limits(
    limits_path: Path | None = None,
    spec_overrides: dict[str, Any] | None = None,
) -> dict[str, Any]:
    path = limits_path or DEFAULT_LIMITS_PATH
    base: dict[str, Any] = {}
    if path.is_file():
        base = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if spec_overrides:
        base = _deep_merge(base, spec_overrides)
    return base


def _bullet_text(item: Any) -> str:
    if isinstance(item, (tuple, list)):
        if len(item) >= 2:
            lead = str(item[0]).strip()
            rest = str(item[1]).strip()
            return f"{lead} {rest}".strip()
        return " ".join(str(x) for x in item)
    return str(item)


def _estimate_wrapped_lines(text: str, box_w_in: float, font_pt: float, char_em: float) -> int:
    if not text:
        return 0
    usable_w = max(0.4, box_w_in - 0.42)
    char_w_in = max(0.03, (font_pt / 72.0) * char_em)
    chars_per_line = max(8, int(usable_w / char_w_in))

    lines = 0
    for para in text.splitlines() or [""]:
        words = para.split()
        if not words:
            lines += 1
            continue
        cur = 0
        lines += 1
        for w in words:
            add = len(w) + (1 if cur > 0 else 0)
            if cur + add > chars_per_line:
                lines += 1
                cur = len(w)
            else:
                cur += add
    return lines


def _check_font_range(
    issues: list[ValidationIssue],
    limits: dict[str, Any],
    key: str,
    size_val: float | None,
    slide_num: int,
    layout: str,
    target: str,
) -> float:
    fs_cfg = limits.get("font_sizes", {}).get(key, {})
    default_pt = float(fs_cfg.get("default", 11.0))
    if size_val is None:
        return default_pt

    val = float(size_val)
    min_pt = float(fs_cfg.get("min", 6.0))
    max_pt = float(fs_cfg.get("max", 72.0))
    if val < min_pt:
        issues.append(
            ValidationIssue(
                "WARN",
                slide_num,
                layout,
                target,
                f"font_size={val}pt por debajo del mínimo legible ({min_pt}pt)",
                f"subir font_size al menos a {min_pt}pt",
            )
        )
    elif val > max_pt:
        issues.append(
            ValidationIssue(
                "WARN",
                slide_num,
                layout,
                target,
                f"font_size={val}pt supera el máximo recomendado ({max_pt}pt)",
                f"reducir font_size a <= {max_pt}pt",
            )
        )
    return val


def _check_card(
    issues: list[ValidationIssue],
    limits: dict[str, Any],
    card: dict[str, Any],
    box_w: float,
    box_h: float,
    slide_num: int,
    layout: str,
    card_label: str,
    default_bullet_pt: float = 11.0,
) -> None:
    cl = limits.get("char_limits", {}).get("card", {})
    gf = limits.get("geometry_fit", {})
    char_em = float(gf.get("sans_char_width_em", 0.51))
    lh_factor = float(gf.get("line_height_factor", 1.24))
    warn_ratio = float(gf.get("warn_fill_ratio", 0.92))

    badge = str(card.get("badge", ""))
    title = str(card.get("title", ""))
    bullets = card.get("bullets") or []

    if badge and len(badge) > int(cl.get("badge", 38)):
        issues.append(
            ValidationIssue(
                "WARN",
                slide_num,
                layout,
                card_label,
                f"badge demasiado largo ({len(badge)} > {cl.get('badge', 38)} chars)",
                "acortar etiqueta superior",
            )
        )
    if title and len(title) > int(cl.get("title", 44)):
        issues.append(
            ValidationIssue(
                "WARN",
                slide_num,
                layout,
                card_label,
                f"título de tarjeta largo ({len(title)} > {cl.get('title', 44)} chars)",
                "resumir título en 1 línea",
            )
        )

    max_bullets = int(cl.get("max_bullets", 5))
    if len(bullets) > max_bullets:
        issues.append(
            ValidationIssue(
                "WARN",
                slide_num,
                layout,
                card_label,
                f"demasiadas viñetas ({len(bullets)} > {max_bullets})",
                "dividir en dos tarjetas o sintetizar",
            )
        )

    bullet_pt = _check_font_range(
        issues,
        limits,
        "card_bullet",
        card.get("font_size") if card.get("font_size") is not None else default_bullet_pt,
        slide_num,
        layout,
        f"{card_label}.font_size",
    )

    if box_w >= 5.2:
        max_b_chars = int(cl.get("bullet_chars_wide", 115))
    elif box_w >= 3.5:
        max_b_chars = int(cl.get("bullet_chars_medium", 85))
    else:
        max_b_chars = int(cl.get("bullet_chars_narrow", 65))

    compact = box_h < 2.15
    used_h = (0.13 if compact else 0.16) + (0.24 if badge else 0.0) + (0.38 if compact else 0.44)
    avail_h = max(0.3, box_h - used_h - 0.12)
    line_h_in = (bullet_pt / 72.0) * lh_factor * (1.12 if compact else 1.15)
    para_gap_in = (4.0 if compact else 6.0) / 72.0

    total_h_est = 0.0
    for idx, b in enumerate(bullets):
        txt = _bullet_text(b)
        if len(txt) > max_b_chars:
            issues.append(
                ValidationIssue(
                    "WARN",
                    slide_num,
                    layout,
                    f"{card_label} viñeta {idx + 1}",
                    f"{len(txt)} chars > {max_b_chars} recomendados para ancho {box_w:.1f}\"",
                    "recortar texto o bajar font_size",
                )
            )
        n_lines = _estimate_wrapped_lines("▸ " + txt, box_w, bullet_pt, char_em)
        total_h_est += n_lines * line_h_in + (para_gap_in if idx > 0 else 0.0)

    if total_h_est > avail_h * warn_ratio:
        fill_pct = int(round((total_h_est / avail_h) * 100))
        suggested_pt = max(9.0, round(bullet_pt - 1.0, 1))
        issues.append(
            ValidationIssue(
                "WARN",
                slide_num,
                layout,
                card_label,
                f"alto estimado al {fill_pct}% de la caja (h={box_h:.2f}\", font={bullet_pt}pt)",
                f"acortar viñetas o probar font_size: {suggested_pt}",
            )
        )


def validate_spec(
    spec: dict[str, Any],
    limits_path: Path | None = None,
) -> list[ValidationIssue]:
    """Ejecuta validación previa completa sobre meta, blocks y todas las slides activas."""
    spec_limits = spec.get("limits") if isinstance(spec.get("limits"), dict) else None
    limits = load_limits(limits_path=limits_path, spec_overrides=spec_limits)
    cl = limits.get("char_limits", {})
    issues: list[ValidationIssue] = []

    # 1. Meta
    meta = spec.get("meta") or {}
    m_lim = cl.get("meta", {})
    if len(str(meta.get("title", ""))) > int(m_lim.get("title", 68)):
        issues.append(
            ValidationIssue(
                "WARN", 0, "meta", "meta.title",
                f"{len(str(meta.get('title', '')))} chars > {m_lim.get('title', 68)}",
                "acortar título principal",
            )
        )
    if len(str(meta.get("subtitle", ""))) > int(m_lim.get("subtitle", 130)):
        issues.append(
            ValidationIssue(
                "WARN", 0, "meta", "meta.subtitle",
                f"{len(str(meta.get('subtitle', '')))} chars > {m_lim.get('subtitle', 130)}",
                "acortar subtítulo",
            )
        )

    # 2. Blocks (opcionales)
    blocks = spec.get("blocks") or []
    b_lim = cl.get("blocks", {})
    if blocks:
        if len(blocks) > int(b_lim.get("max_items", 6)):
            issues.append(
                ValidationIssue(
                    "WARN", 0, "blocks", "blocks",
                    f"{len(blocks)} bloques > máximo recomendado {b_lim.get('max_items', 6)}",
                    "agrupar bloques para que quepan en la barra superior",
                )
            )
        for idx, b in enumerate(blocks, start=1):
            b_title = str(b.get("title", ""))
            b_period = str(b.get("period", ""))
            if len(b_period) > int(b_lim.get("period", 18)):
                issues.append(
                    ValidationIssue(
                        "WARN", 0, "blocks", f"block[{idx}].period",
                        f"'{b_period}' ({len(b_period)} > {b_lim.get('period', 18)} chars)",
                        "acortar periodo",
                    )
                )
            if len(b_title) > int(b_lim.get("title", 18)):
                issues.append(
                    ValidationIssue(
                        "WARN", 0, "blocks", f"block[{idx}].title",
                        f"'{b_title}' ({len(b_title)} > {b_lim.get('title', 18)} chars)",
                        "usar título corto en la barra",
                    )
                )
            summary = b.get("summary") or []
            if len(summary) > int(b_lim.get("summary_items", 3)):
                issues.append(
                    ValidationIssue(
                        "WARN", 0, "blocks", f"block[{idx}].summary",
                        f"{len(summary)} puntos > {b_lim.get('summary_items', 3)}",
                        "dejar máx. 3 puntos en portada",
                    )
                )
            for s_i, s_txt in enumerate(summary, start=1):
                if len(str(s_txt)) > int(b_lim.get("summary_chars", 32)):
                    issues.append(
                        ValidationIssue(
                            "WARN", 0, "blocks", f"block[{idx}].summary[{s_i}]",
                            f"{len(str(s_txt))} chars > {b_lim.get('summary_chars', 32)}",
                            "resumir línea",
                        )
                    )

    # 3. Slides
    active_num = 0
    for s_cfg in spec.get("slides", []):
        if s_cfg.get("enabled", True) is False:
            continue
        active_num += 1
        layout = str(s_cfg.get("layout", "columns")).lower().strip()

        if layout == "cover_roadmap":
            cr_lim = cl.get("cover_roadmap", {})
            trans = s_cfg.get("transversal") or {}
            badge = str(trans.get("badge", ""))
            steps = trans.get("steps") or []
            if len(badge) > int(cr_lim.get("transversal_badge", 82)):
                issues.append(
                    ValidationIssue(
                        "WARN", active_num, layout, "transversal.badge",
                        f"{len(badge)} chars > {cr_lim.get('transversal_badge', 82)}",
                        "acortar texto de banda transversal",
                    )
                )
            if len(steps) > int(cr_lim.get("max_steps", 5)):
                issues.append(
                    ValidationIssue(
                        "WARN", active_num, layout, "transversal.steps",
                        f"{len(steps)} pasos > {cr_lim.get('max_steps', 5)}",
                        "reducir pasos",
                    )
                )
            for si, st in enumerate(steps, start=1):
                if len(str(st)) > int(cr_lim.get("step_chars", 30)):
                    issues.append(
                        ValidationIssue(
                            "WARN", active_num, layout, f"transversal.steps[{si}]",
                            f"{len(str(st))} chars > {cr_lim.get('step_chars', 30)}",
                            "acortar etiqueta de paso",
                        )
                    )
            continue

        if layout in ("cover_hero", "section_divider"):
            continue

        # Cabecera de contenido
        h_lim = cl.get("slide_header", {})
        kicker = str(s_cfg.get("kicker", ""))
        title = str(s_cfg.get("title", ""))
        subtitle = str(s_cfg.get("subtitle", ""))

        if len(kicker) > int(h_lim.get("kicker", 72)):
            issues.append(
                ValidationIssue(
                    "WARN", active_num, layout, "kicker",
                    f"{len(kicker)} chars > {h_lim.get('kicker', 72)}",
                    "acortar kicker",
                )
            )
        if len(title) > int(h_lim.get("title", 74)):
            issues.append(
                ValidationIssue(
                    "WARN", active_num, layout, "title",
                    f"{len(title)} chars > {h_lim.get('title', 74)}",
                    "acortar titular para que no salte a 2 líneas",
                )
            )
        if len(subtitle) > int(h_lim.get("subtitle", 125)):
            issues.append(
                ValidationIssue(
                    "WARN", active_num, layout, "subtitle",
                    f"{len(subtitle)} chars > {h_lim.get('subtitle', 125)}",
                    "acortar subtítulo",
                )
            )

        # Geometría útil de la slide (con o sin barra de bloques y callout)
        use_blocks = bool(blocks) and (
            s_cfg.get("show_blocks")
            if s_cfg.get("show_blocks") is not None
            else (s_cfg.get("block") is not None)
        )
        y_cur = 0.96 if use_blocks else 0.44
        if kicker:
            y_cur += 0.24
        if title:
            y_cur += 0.48
        if subtitle:
            y_cur += 0.36
        body_top = max(y_cur + 0.14, 2.20 if use_blocks else 1.66)

        callout = s_cfg.get("callout")
        body_bottom = 5.92 if callout else 6.82
        body_h = max(1.8, body_bottom - body_top)

        if callout:
            co_lim = cl.get("callout", {})
            c_tag = str(callout.get("tag", ""))
            c_txt = str(callout.get("text", ""))
            if len(c_tag) > int(co_lim.get("tag", 22)):
                issues.append(
                    ValidationIssue(
                        "WARN", active_num, layout, "callout.tag",
                        f"{len(c_tag)} chars > {co_lim.get('tag', 22)}",
                        "acortar etiqueta del callout",
                    )
                )
            if len(c_txt) > int(co_lim.get("text", 145)):
                issues.append(
                    ValidationIssue(
                        "WARN", active_num, layout, "callout.text",
                        f"{len(c_txt)} chars > {co_lim.get('text', 145)}",
                        "resumir mensaje inferior",
                    )
                )

        # Validación específica por layout
        if layout == "columns":
            cards = s_cfg.get("cards") or []
            n = max(1, len(cards))
            gap = 0.24 if n <= 2 else 0.20
            cw = (CONTENT_W_IN - gap * (n - 1)) / n
            default_pt = 11.2 if n <= 3 else 10.2
            for i, c in enumerate(cards, start=1):
                _check_card(issues, limits, c, cw, body_h, active_num, layout, f"Card #{i}", default_pt)

        elif layout == "grid":
            cards = s_cfg.get("cards") or []
            cols = int(s_cfg.get("cols", 2))
            rows = max(1, math.ceil(len(cards) / cols))
            cw = (CONTENT_W_IN - 0.22 * (cols - 1)) / cols
            ch = (body_h - 0.18 * (rows - 1)) / rows
            for i, c in enumerate(cards, start=1):
                _check_card(issues, limits, c, cw, ch, active_num, layout, f"Grid Card #{i}", 10.8)

        elif layout == "kpis_and_cards":
            stats = s_cfg.get("stats") or []
            cards = s_cfg.get("cards") or []
            st_lim = cl.get("stat_box", {})
            for i, st in enumerate(stats, start=1):
                _check_font_range(
                    issues, limits, "stat_value", st.get("font_size"), active_num, layout, f"Stat #{i}.font_size"
                )
                if len(str(st.get("kicker", ""))) > int(st_lim.get("kicker", 26)):
                    issues.append(
                        ValidationIssue(
                            "WARN", active_num, layout, f"Stat #{i}.kicker",
                            f"{len(str(st.get('kicker', '')))} chars > {st_lim.get('kicker', 26)}",
                            "acortar etiqueta KPI",
                        )
                    )
                if len(str(st.get("value", ""))) > int(st_lim.get("value", 16)):
                    issues.append(
                        ValidationIssue(
                            "WARN", active_num, layout, f"Stat #{i}.value",
                            f"'{st.get('value', '')}' ({len(str(st.get('value', '')))} > {st_lim.get('value', 16)} chars)",
                            "acortar cifra o reducir font_size",
                        )
                    )
                if len(str(st.get("caption", ""))) > int(st_lim.get("caption", 55)):
                    issues.append(
                        ValidationIssue(
                            "WARN", active_num, layout, f"Stat #{i}.caption",
                            f"{len(str(st.get('caption', '')))} chars > {st_lim.get('caption', 55)}",
                            "acortar descripción KPI",
                        )
                    )
            if cards:
                cy = body_top + (1.44 if stats else 0.0)
                ch = max(1.4, body_bottom - cy)
                cw = (CONTENT_W_IN - 0.24 * (len(cards) - 1)) / len(cards)
                for i, c in enumerate(cards, start=1):
                    _check_card(issues, limits, c, cw, ch, active_num, layout, f"Card #{i}", 10.8)

        elif layout == "flow_steps":
            cards = s_cfg.get("cards") or []
            n = max(1, len(cards))
            cw = (CONTENT_W_IN - 0.42 * (n - 1)) / n
            for i, c in enumerate(cards, start=1):
                _check_card(issues, limits, c, cw, body_h, active_num, layout, f"Paso #{i}", 10.5)

        elif layout == "hub_convergence":
            origins = (s_cfg.get("origins") or [])[:2]
            target = s_cfg.get("target") or {}
            if origins:
                oh = (body_h - 0.18 * (len(origins) - 1)) / len(origins)
                for i, org in enumerate(origins, start=1):
                    _check_card(issues, limits, org, 3.35, oh, active_num, layout, f"Origin #{i}", 10.2)
            right_w = CONTENT_W_IN - 3.35 - 3.55 - (2 * 0.46)
            _check_card(issues, limits, target, right_w, body_h, active_num, layout, "Target", 10.5)

        elif layout == "comparison_table":
            tbl = s_cfg.get("table") or {}
            t_lim = cl.get("table", {})
            headers = tbl.get("headers") or []
            rows = tbl.get("rows") or []
            if len(headers) > int(t_lim.get("max_cols", 5)):
                issues.append(
                    ValidationIssue(
                        "WARN", active_num, layout, "table.headers",
                        f"{len(headers)} columnas > {t_lim.get('max_cols', 5)}",
                        "reducir columnas para mantener legibilidad",
                    )
                )
            if len(rows) > int(t_lim.get("max_rows", 7)):
                issues.append(
                    ValidationIssue(
                        "WARN", active_num, layout, "table.rows",
                        f"{len(rows)} filas > {t_lim.get('max_rows', 7)}",
                        "dividir tabla en dos slides",
                    )
                )
            for ci, h_txt in enumerate(headers, start=1):
                if len(str(h_txt)) > int(t_lim.get("header_chars", 26)):
                    issues.append(
                        ValidationIssue(
                            "WARN", active_num, layout, f"table.headers[{ci}]",
                            f"{len(str(h_txt))} chars > {t_lim.get('header_chars', 26)}",
                            "acortar cabecera",
                        )
                    )
            for ri, row in enumerate(rows, start=1):
                for ci, cell in enumerate(row, start=1):
                    if len(str(cell)) > int(t_lim.get("cell_chars", 36)):
                        issues.append(
                            ValidationIssue(
                                "WARN", active_num, layout, f"table.row[{ri}][{ci}]",
                                f"{len(str(cell))} chars > {t_lim.get('cell_chars', 36)}",
                                "sintetizar celda",
                            )
                        )

        elif layout == "code_and_cards":
            code_cfg = s_cfg.get("code") or {}
            cards = s_cfg.get("cards") or []
            c_lim = cl.get("code_window", {})
            code_pt = _check_font_range(
                issues, limits, "code", code_cfg.get("font_size"), active_num, layout, "code.font_size"
            )
            lines = str(code_cfg.get("snippet", "")).strip("\n").splitlines()
            max_lines = int(c_lim.get("max_lines", 16))
            max_chars = int(c_lim.get("max_line_chars", 64))
            # Ajuste dinámico si la fuente es mayor a 10pt o no hay barra de bloques
            if code_pt > 10.5:
                max_lines = max(8, int(max_lines * (10.0 / code_pt)))
            if len(lines) > max_lines:
                issues.append(
                    ValidationIssue(
                        "WARN", active_num, layout, "code.snippet",
                        f"{len(lines)} líneas > {max_lines} recomendadas con font_size={code_pt}pt",
                        "extraer solo el fragmento clave o bajar font_size",
                    )
                )
            for li, ltxt in enumerate(lines, start=1):
                if len(ltxt) > max_chars:
                    issues.append(
                        ValidationIssue(
                            "WARN", active_num, layout, f"code línea {li}",
                            f"{len(ltxt)} chars > {max_chars}",
                            "partir línea para evitar corte horizontal",
                        )
                    )
            if cards:
                rw = CONTENT_W_IN * 0.44 - 0.24
                ch_card = (body_h - 0.18 * (len(cards) - 1)) / len(cards)
                for i, c in enumerate(cards, start=1):
                    _check_card(issues, limits, c, rw, ch_card, active_num, layout, f"Card #{i}", 10.5)

        elif layout == "chart_and_cards":
            cards = s_cfg.get("cards") or []
            if cards:
                rw = CONTENT_W_IN * 0.44 - 0.24
                ch_card = (body_h - 0.18 * (len(cards) - 1)) / len(cards)
                for i, c in enumerate(cards, start=1):
                    _check_card(issues, limits, c, rw, ch_card, active_num, layout, f"Card #{i}", 10.5)

        elif layout == "timeline":
            ms = s_cfg.get("milestones") or []
            tl_lim = cl.get("timeline", {})
            if len(ms) > int(tl_lim.get("max_milestones", 5)):
                issues.append(
                    ValidationIssue(
                        "WARN", active_num, layout, "milestones",
                        f"{len(ms)} hitos > {tl_lim.get('max_milestones', 5)}",
                        "reducir hitos en una sola línea temporal",
                    )
                )
            if ms:
                cw = (CONTENT_W_IN - 0.18 * (len(ms) - 1)) / len(ms)
                ch = max(1.5, body_h - 0.78)
                for i, m in enumerate(ms, start=1):
                    _check_card(issues, limits, m, cw, ch, active_num, layout, f"Hito #{i}", 10.5)

        elif layout == "image_and_cards":
            img_cfg = s_cfg.get("image") or {}
            cards = s_cfg.get("cards") or []
            ratio = float(img_cfg.get("width_ratio", 0.50))
            if cards:
                cw = CONTENT_W_IN * (1.0 - ratio) - 0.24
                ch_card = (body_h - 0.18 * (len(cards) - 1)) / len(cards)
                for i, c in enumerate(cards, start=1):
                    _check_card(issues, limits, c, cw, ch_card, active_num, layout, f"Card #{i}", 10.5)

    return issues

