#!/usr/bin/env python3
"""
build_proximos_pasos.py — Genera la presentación editable `proximos_pasos.pptx`
a partir del esquema manuscrito de hoja de ruta anual y construcción de valor.

Ejemplos de uso:
  uv run python build_proximos_pasos.py
  uv run python build_proximos_pasos.py --theme light -o proximos_pasos_claro.pptx
  uv run python build_proximos_pasos.py --theme both
"""

from __future__ import annotations

import argparse
from pathlib import Path

from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from slide_kit import (
    CONTENT_W_IN,
    FONT_MONO,
    FONT_SANS,
    MARGIN_X_IN,
    BlockDef,
    SlideDeck,
)


BLOCKS: list[BlockDef] = [
    BlockDef(
        code="01",
        period="QUÉ LLEVAMOS",
        short_title="MVP y Base",
        summary=[
            "Idea + diseño prototipo",
            "Infra, stack y MVP listos",
            "Testing en casa (600€ + ???)",
        ],
    ),
    BlockDef(
        code="02",
        period="DIC – FEB",
        short_title="Validación",
        summary=[
            "Familia y testing cercano",
            "Prospección restaurantes",
            "Tirada certif. + Plan negocio",
        ],
    ),
    BlockDef(
        code="03",
        period="MAR – ABR",
        short_title="Pre-mercado",
        summary=[
            "Legalidad y contratos",
            "Estimar precios y gastos",
            "Web, distribución y publi",
        ],
    ),
    BlockDef(
        code="04",
        period="MAY – JUN",
        short_title="Empresa y F&F",
        summary=[
            "Certificación oficial",
            "Empresa y pacto socios",
            "Ronda F&F: 10k€ (¿1%?)",
        ],
    ),
    BlockDef(
        code="05",
        period="JUL – 2027",
        short_title="Comercial",
        summary=[
            "Jul–Dic: Comercial ???",
            "Primeras ventas reales",
            "2027: Crecer ???",
        ],
    ),
    BlockDef(
        code="06",
        period="FUTURO",
        short_title="Escenarios",
        summary=[
            "Normativa (IoT → Baliza)",
            "Certificar temperatura",
            "Crecimiento boca a boca",
        ],
    ),
]


def build_deck(output_path: Path, theme_name: str = "dark", reserve_pip: bool = False) -> Path:
    deck = SlideDeck(
        title="De la Idea a la Empresa: Hoja de Ruta y Valor",
        subtitle="Planificación anual por bloques: validación en hostelería, certificación, pacto de socios y escalado",
        author="Jose",
        footer_label="HOJA DE RUTA ESTRATÉGICA  ·  DE PROTOTIPO A EMPRESA",
        blocks=BLOCKS,
        theme=theme_name,
        reserve_pip=reserve_pip,
    )
    t = deck.theme

    # =========================================================================
    # SLIDE 1 — Portada + Mapa Global (Índice de Bloques)
    # =========================================================================
    deck.add_cover_roadmap_slide(
        kicker="PLANIFICACIÓN ANUAL  ·  ÍNDICE DE BLOQUES",
        transversal_badge="HILO CONDUCTOR TRANSVERSAL  //  ¿CÓMO CONSTRUIMOS Y DEFENDEMOS EL VALOR DE LA EMPRESA?",
        transversal_steps=[
            "Hoy: 600 € + horas",
            "Validación calle + Plan",
            "Escandallo + Legalidad",
            "Socios + F&F (10k€ / ¿%?)",
            "Tracción + Escala 2027",
        ],
        notes=(
            "Portada e índice visual de toda la presentación. "
            "Arriba mostramos los 6 bloques en los que ordenamos el año, desde lo que ya tenemos construido "
            "hasta los escenarios futuros. Abajo marcamos la pregunta transversal del papel: ¿cuánto vale la empresa en cada etapa?"
        ),
    )

    # =========================================================================
    # SLIDE 2 — Bloque 01: Qué llevamos (Punto de partida)
    # =========================================================================
    s2 = deck.add_content_slide(
        active_block_idx=0,
        kicker="BLOQUE 01  //  QUÉ LLEVAMOS HOY",
        title="Punto de partida: del concepto al MVP validado en casa",
        subtitle="Todo el riesgo técnico inicial ya se ha asumido y resuelto antes de salir al mercado",
        notes=(
            "Empezamos repasando qué llevamos ya hecho. No estamos en fase de idea en una servilleta: "
            "ya hay diseño, prototipo físico construido, infraestructura técnica funcionando y pruebas reales en casa. "
            "La primera incógnita es cómo traducir los 600 euros de materiales más todas las horas invertidas en valor inicial."
        ),
    )

    col_gap = 0.22
    col_w = (CONTENT_W_IN - 2 * col_gap) / 3
    y_cards = 2.20
    h_cards = 3.68

    deck.add_card(
        s2,
        MARGIN_X_IN,
        y_cards,
        col_w,
        h_cards,
        badge="01 · PRODUCTO FÍSICO",
        title="Idea, Diseño y Prototipo",
        accent_color=t.secondary,
        bullets=[
            ("Idea aterrizada:", "problema concreto definido y propuesta de solución clara."),
            ("Prototipo y diseño:", "iteración de formato físico, sensores y electrónica."),
            ("Construcción de prototipo:", "unidad funcional ensamblada y operativa."),
        ],
    )
    deck.add_card(
        s2,
        MARGIN_X_IN + col_w + col_gap,
        y_cards,
        col_w,
        h_cards,
        badge="02 · PLATAFORMA TÉCNICA",
        title="Infraestructura y MVP",
        accent_color=t.accent,
        bullets=[
            ("Infra y Stack:", "arquitectura técnica elegida de extremo a extremo."),
            ("Construcción de infra:", "backend, conectividad y recepción de datos listos."),
            ("Mínimo Viable (MVP):", "sistema completo funcionando de punta a punta."),
        ],
    )
    deck.add_card(
        s2,
        MARGIN_X_IN + 2 * (col_w + col_gap),
        y_cards,
        col_w,
        h_cards,
        badge="03 · VALIDACIÓN Y COSTE",
        title="Testing en Casa e Inversión",
        accent_color=t.warning,
        bullets=[
            ("Testing en casa:", "estabilidad comprobada en entorno controlado."),
            ("Coste directo:", "600 € + ??? en componentes, pruebas e iteraciones."),
            ("Horas de ingeniería:", "capital intelectual clave aún sin valorar en euros."),
        ],
    )

    deck.add_callout_bar(
        s2,
        badge_text="PRECIO Y VALOR ???",
        message=(
            "Coste directo acumulado: 600 € + ??? de desarrollo propio. "
            "¿Qué valor base tiene hoy el activo tecnológico antes de validar ventas en calle?"
        ),
    )

    # =========================================================================
    # SLIDE 3 — Bloque 02: Diciembre – Febrero (Validación y pre-certificación)
    # =========================================================================
    s3 = deck.add_content_slide(
        active_block_idx=1,
        kicker="BLOQUE 02  //  DICIEMBRE – FEBRERO",
        title="Salir de casa: validación real, tirada y plan de negocio",
        subtitle="Tres meses para contrastar el producto con hostelería y preparar la base técnica y financiera",
        notes=(
            "Entre diciembre y febrero damos el salto fuera de casa. "
            "Por un lado apoyarnos en familia para primeras pruebas controladas; por otro, pisar calle haciendo prospección "
            "en restaurantes. A la vez fabricamos la nueva tirada orientada a certificación y redactamos el plan de negocio."
        ),
    )

    grid_gap_x = 0.24
    grid_gap_y = 0.20
    gw = (CONTENT_W_IN - grid_gap_x) / 2
    gh = (3.68 - grid_gap_y) / 2

    deck.add_card(
        s3,
        MARGIN_X_IN,
        2.20,
        gw,
        gh,
        badge="ENTORNO CERCANO",
        title="Familia y ¿Testing en Familia?",
        accent_color=t.secondary,
        bullets=[
            ("Apoyo inicial:", "primer círculo de confianza para contrastar la idea."),
            ("Testing fuera de casa:", "detectar fallos de instalación o conectividad real."),
        ],
    )
    deck.add_card(
        s3,
        MARGIN_X_IN + gw + grid_gap_x,
        2.20,
        gw,
        gh,
        badge="MERCADO REAL",
        title="Prospección en Restaurantes",
        accent_color=t.accent,
        bullets=[
            ("Escuchar al hostelero:", "validar dolor real, rutina de cámaras y objeciones."),
            ("Disposición de pago:", "medir interés real antes de fijar tarifas definitivas."),
        ],
    )
    deck.add_card(
        s3,
        MARGIN_X_IN,
        2.20 + gh + grid_gap_y,
        gw,
        gh,
        badge="HARDWARE PRE-HOMOLOGACIÓN",
        title="Nueva Tirada para Certificación",
        accent_color=t.purple,
        bullets=[
            ("Iteración industrializable:", "cerrar diseño electrónico pensando en laboratorio."),
            ("Palanca directa de valor:", "conecta esta tirada con el salto de valoración en mayo."),
        ],
    )
    deck.add_card(
        s3,
        MARGIN_X_IN + gw + grid_gap_x,
        2.20 + gh + grid_gap_y,
        gw,
        gh,
        badge="ESTRATEGIA Y SOCIOS",
        title="Plan de Negocio Inicial",
        accent_color=t.warning,
        bullets=[
            ("Aterrizar hipótesis:", "volumen objetivo, inversión necesaria y retorno."),
            ("Pieza llave:", "imprescindible para alinear el futuro Contrato de Socios."),
        ],
    )

    deck.add_callout_bar(
        s3,
        badge_text="VALOR EN FEB ???",
        message=(
            "Con feedback real de restaurantes, una tirada lista para certificar y un Plan de Negocio escrito, "
            "el proyecto deja de ser un hobby técnico."
        ),
    )

    # =========================================================================
    # SLIDE 4 — Bloque 03: Marzo – Abril (Estructura legal, precios y canal)
    # =========================================================================
    s4 = deck.add_content_slide(
        active_block_idx=2,
        kicker="BLOQUE 03  //  MARZO – ABRIL",
        title="Preparar la pista: legalidad, precios y distribución",
        subtitle="Construir el envoltorio legal, económico y comercial antes de abrir ventas y constituir sociedad",
        notes=(
            "En marzo y abril preparamos toda la infraestructura de negocio: contratos y requisitos legales, "
            "cálculo riguroso de precios y gastos para no vender a pérdidas, y nuestros canales de web, distribución y publicidad."
        ),
    )

    deck.add_card(
        s4,
        MARGIN_X_IN,
        2.20,
        col_w,
        h_cards,
        badge="01 · BLINDAJE JURÍDICO",
        title="Legalidad y Contratos",
        accent_color=t.accent,
        bullets=[
            ("Marco regulatorio:", "requisitos legales de venta de hardware y datos."),
            ("Contratos tipo:", "condiciones de servicio, garantías, SLA y privacidad."),
            ("Proveedores:", "asegurar fabricación y suministro sin riesgos ocultos."),
        ],
    )
    deck.add_card(
        s4,
        MARGIN_X_IN + col_w + col_gap,
        2.20,
        col_w,
        h_cards,
        badge="02 · UNIT ECONOMICS",
        title="Estimar Precios y Gastos",
        accent_color=t.warning,
        bullets=[
            ("Escandallo unitario:", "coste exacto por dispositivo fabricado en tirada."),
            ("Gastos recurrentes:", "servidor, conectividad IoT, soporte y estructura."),
            ("Modelo de ingresos:", "pago único de equipo vs cuota mensual de servicio."),
        ],
    )
    deck.add_card(
        s4,
        MARGIN_X_IN + 2 * (col_w + col_gap),
        2.20,
        col_w,
        h_cards,
        badge="03 · GO-TO-MARKET",
        title="Web, Distribución y Publi",
        accent_color=t.secondary,
        bullets=[
            ("Web comercial:", "escaparate claro orientado a conversión y confianza."),
            ("Distribución:", "logística de envío, autoinstalación o canal técnico."),
            ("Publicidad:", "primeros impactos segmentados en hostelería y frío."),
        ],
    )

    deck.add_callout_bar(
        s4,
        badge_text="MARGEN Y PVP ???",
        message=(
            "Objetivo crítico de abril: transformar el «600 € + ???» inicial en un coste unitario exacto "
            "y un precio comercial con margen sano."
        ),
    )

    # =========================================================================
    # SLIDE 5 — Bloque 04 (Parte A): Mayo – Junio (Certificación y Empresa)
    # =========================================================================
    s5 = deck.add_content_slide(
        active_block_idx=3,
        kicker="BLOQUE 04 (PARTE 1)  //  MAYO – JUNIO: HITOS ESTRUCTURALES",
        title="El punto de inflexión: Certificación oficial y Empresa",
        subtitle="El proyecto supera la barrera regulatoria y se formaliza jurídicamente entre los socios",
        notes=(
            "Mayo y junio son el corazón estratégico del año. Aquí ocurren dos hitos que cambian por completo "
            "la naturaleza del proyecto: conseguimos la certificación del dispositivo y constituimos formalmente la empresa "
            "junto con el contrato de socios."
        ),
    )

    panel_w = (CONTENT_W_IN - 0.30) / 2
    deck.add_card(
        s5,
        MARGIN_X_IN,
        2.20,
        panel_w,
        3.68,
        badge="HITO TÉCNICO Y REGULATORIO",
        title="Certificación del Producto",
        accent_color=t.secondary,
        bullets=[
            ("Homologación oficial:", "culmina el trabajo de la nueva tirada iniciada en invierno."),
            ("Permiso para vender:", "desbloquea comercialización legal sin fricciones."),
            ("Barrera competitiva:", "deja atrás a prototipos caseros y sube el valor del activo."),
            ("Confianza B2B:", "argumento decisivo ante restaurantes e inspecciones."),
        ],
    )
    deck.add_card(
        s5,
        MARGIN_X_IN + panel_w + 0.30,
        2.20,
        panel_w,
        3.68,
        badge="HITO SOCIETARIO Y DE GOBIERNO",
        title="Empresa + Contrato de Socios",
        accent_color=t.accent,
        bullets=[
            ("Constitución societaria:", "vehículo legal listo para facturar y captar inversión."),
            ("Contrato de socios:", "reparto de equity, roles, dedicación y toma de decisiones."),
            ("Cláusulas clave:", "permanencia (vesting), salidas y aportaciones previas."),
            ("Alineación previa:", "cerrar reglas internas antes de meter dinero externo (F&F)."),
        ],
    )

    deck.add_callout_bar(
        s5,
        badge_text="EL CRUCE CLAVE",
        message=(
            "Certificación + Empresa constituida convierten el prototipo en un activo invertible. "
            "Siguiente paso inmediato: fijar valoración y abrir la ronda F&F."
        ),
        accent_color=t.accent,
        soft_fill=t.accent_soft,
    )

    # =========================================================================
    # SLIDE 6 — Bloque 04 (Parte B): Las flechas de Valor y Ronda F&F 10k
    # =========================================================================
    s6 = deck.add_content_slide(
        active_block_idx=3,
        kicker="BLOQUE 04 (PARTE 2)  //  MAYO – JUNIO: VALORACIÓN Y RONDA F&F",
        title="El cruce de tus flechas: Valor, Socios y Ronda F&F (10k €)",
        subtitle="Traducción directa de las conexiones del esquema manuscrito entre plan, socios y dilución",
        notes=(
            "Esta diapositiva refleja exactamente las flechas que dibujaste en el papel. "
            "La nueva tirada y el plan de negocio alimentan la pregunta central: ¿cuánto vale la empresa? "
            "Esa valoración se cruza con el contrato de socios y aterriza en la ronda Friends and Family de 10.000 euros. "
            "Ojo al dato financiero: dar un 1% por 10.000 € implica valorar la empresa en 1 millón de euros."
        ),
    )

    # Columna izquierda: 2 cajas origen (Dic-Abr)
    left_w = 3.35
    mid_w = 3.55
    right_w = CONTENT_W_IN - left_w - mid_w - (2 * 0.46)  # ~4.21"

    deck.add_card(
        s6,
        MARGIN_X_IN,
        2.22,
        left_w,
        1.72,
        badge="DESDE DIC – FEB",
        title="Nueva Tirada Certif.",
        accent_color=t.purple,
        bullet_font_size=10.5,
        title_font_size=13.0,
        bullets=[
            "Activo físico tangible y homologable.",
            "Reduce riesgo tecnológico ante socios.",
        ],
    )
    deck.add_card(
        s6,
        MARGIN_X_IN,
        4.14,
        left_w,
        1.72,
        badge="DESDE DIC – ABR",
        title="Plan de Negocio y Precios",
        accent_color=t.accent,
        bullet_font_size=10.5,
        title_font_size=13.0,
        bullets=[
            "Márgenes, mercado y proyecciones.",
            "Justifica con números la valoración.",
        ],
    )

    # Flechas izquierda -> centro
    arr1_x = MARGIN_X_IN + left_w + 0.08
    deck.add_arrow(s6, arr1_x, 2.95, 0.30, 0.24, fill_color=t.purple)
    deck.add_arrow(s6, arr1_x, 4.88, 0.30, 0.24, fill_color=t.accent)

    # Nodo central: Valor <-> Contrato de Socios
    mid_x = MARGIN_X_IN + left_w + 0.46
    deck.add_box(
        s6,
        mid_x,
        2.22,
        mid_w,
        3.64,
        fill_color=t.surface_alt,
        border_color=t.warning,
        border_pt=1.6,
        radius_in=0.12,
    )
    deck.add_pill(
        s6,
        mid_x + 0.22,
        2.42,
        mid_w - 0.44,
        0.54,
        "¿VALOR DE LA EMPRESA?",
        fill_color=t.warning,
        text_color=t.accent_text_on_solid,
        font_size=10.5,
        font_name=FONT_MONO,
        radius_in=0.08,
    )
    deck.add_text(
        s6,
        mid_x + 0.22,
        3.08,
        mid_w - 0.44,
        0.42,
        "⇅  Negociación cruzada",
        font_size=11.5,
        color=t.warning,
        bold=True,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    deck.add_pill(
        s6,
        mid_x + 0.22,
        3.56,
        mid_w - 0.44,
        0.52,
        "CONTRATO DE SOCIOS",
        fill_color=t.surface,
        text_color=t.text,
        border_color=t.accent,
        font_size=10.0,
        font_name=FONT_MONO,
        radius_in=0.08,
    )
    deck.add_text(
        s6,
        mid_x + 0.22,
        4.24,
        mid_w - 0.44,
        1.45,
        "Fijar cuánto vale lo aportado hoy define tanto el reparto entre fundadores como el precio por participación de la ronda.",
        font_size=10.8,
        color=t.muted,
        align=PP_ALIGN.CENTER,
    )

    # Flecha centro -> derecha
    arr2_x = mid_x + mid_w + 0.08
    deck.add_arrow(s6, arr2_x, 3.92, 0.30, 0.28, fill_color=t.warning)

    # Columna derecha: Ronda F&F 10.000 € y escala de valoración
    right_x = mid_x + mid_w + 0.46
    deck.add_card(
        s6,
        right_x,
        2.22,
        right_w,
        3.64,
        badge="ENTRADA DE CAPITAL CERCANO",
        title="Ronda F&F: 10.000 € (¿1% ??)",
        accent_color=t.secondary,
        bullet_font_size=10.5,
        title_font_size=13.5,
        bullets=[
            ("Objetivo de caja:", "10.000 € (Friends & Family) para lanzar mercado."),
            ("Si cedemos 1%:", "valora la empresa en 1.000.000 € (muy exigente en semilla)."),
            ("Si cedemos 5%:", "valoración implícita de 200.000 € post-money."),
            ("Si cedemos 10%:", "valoración implícita de 100.000 € (estándar F&F inicial)."),
        ],
    )

    deck.add_callout_bar(
        s6,
        badge_text="RONDA 10K / ¿%?",
        message=(
            "La matemática del «10 mil → 1% ??»: decidir qué valoración es justa y defendible con "
            "familia y amigos sin bloquear futuras rondas."
        ),
    )

    # =========================================================================
    # SLIDE 7 — Bloque 05: Julio – Diciembre y 2027
    # =========================================================================
    s7 = deck.add_content_slide(
        active_block_idx=4,
        kicker="BLOQUE 05  //  JULIO – DICIEMBRE Y SALTO A 2027",
        title="Tracción comercial en la 2ª mitad del año y horizonte 2027",
        subtitle="Con producto certificado, sociedad activa y capital F&F, todo el foco pasa a vender y aprender",
        notes=(
            "En la segunda mitad del año y 2027 tu papel deja interrogantes a propósito: Comercial ??? y Crecer ???. "
            "Es sano que sea así ahora mismo, porque el canal exacto de ventas y la vía de crecimiento dependerán "
            "de las métricas reales de los primeros restaurantes clientes."
        ),
    )

    deck.add_card(
        s7,
        MARGIN_X_IN,
        2.20,
        panel_w,
        3.68,
        badge="JULIO – DICIEMBRE  ·  FASE DE MERCADO",
        title="Despliegue Comercial (???)",
        accent_color=t.accent,
        bullets=[
            ("Modelo de venta a validar:", "venta directa, instaladores de frío/hostelería o canal online."),
            ("Primeros clientes de pago:", "convertir los contactos de prospección en facturación recurrente."),
            ("Operativa real:", "medir tiempos de soporte, fiabilidad en local y tasa de baja."),
            ("Ajuste de oferta:", "afinar discurso comercial según qué argumento cierre más ventas."),
        ],
    )
    deck.add_card(
        s7,
        MARGIN_X_IN + panel_w + 0.30,
        2.20,
        panel_w,
        3.68,
        badge="HORIZONTE 2027  ·  ESCALADO",
        title="2027: ¿Cómo Crecer? (???)",
        accent_color=t.purple,
        bullets=[
            ("Industrialización:", "pasar de tiradas cortas a fabricación en volumen con menor coste."),
            ("Expansión comercial:", "ampliar zonas geográficas, acuerdos de distribución o equipo."),
            ("Estrategia financiera:", "crecer con caja generada por clientes vs abrir ronda semilla."),
            ("Nuevas verticales:", "explorar otros sectores con control térmico más allá de restaurantes."),
        ],
    )

    deck.add_callout_bar(
        s7,
        badge_text="DECISIONES ABIERTAS",
        message=(
            "Las interrogaciones de Jul–Dic y 2027 se despejan con datos reales de ventas y retención "
            "durante los primeros meses en calle."
        ),
        accent_color=t.purple,
        soft_fill=t.purple_soft,
    )

    # =========================================================================
    # SLIDE 8 — Bloque 06: Posibles Escenarios Futuros
    # =========================================================================
    s8 = deck.add_content_slide(
        active_block_idx=5,
        kicker="BLOQUE 06  //  POSIBLES ESCENARIOS FUTUROS",
        title="Palancas de futuro y vientos de cola del mercado",
        subtitle="Tres escenarios que pueden multiplicar la demanda o blindar nuestra ventaja competitiva",
        notes=(
            "Cerramos con la columna derecha de tu esquema: los posibles escenarios futuros. "
            "Hay tres catalizadores muy potentes: un endurecimiento normativo estilo baliza IoT obligatoria, "
            "dar el paso a certificar temperatura de forma oficial y el efecto red del boca a boca entre hosteleros."
        ),
    )

    deck.add_card(
        s8,
        MARGIN_X_IN,
        2.20,
        col_w,
        h_cards,
        badge="ESCENARIO 01 · REGULACIÓN",
        title="Normativa: IoT → «Efecto Baliza»",
        accent_color=t.warning,
        bullets=[
            ("Endurecimiento legal:", "exigencia de registro conectado y trazable en tiempo real."),
            ("Analogía Baliza DGT:", "cuando la ley obliga, el mercado pasa de opcional a masivo."),
            ("Ventaja del primero:", "llegar ya certificados permite capturar la ola desde el día 1."),
        ],
    )
    deck.add_card(
        s8,
        MARGIN_X_IN + col_w + col_gap,
        2.20,
        col_w,
        h_cards,
        badge="ESCENARIO 02 · DIFERENCIACIÓN",
        title="Certificar Temperatura",
        accent_color=t.accent,
        bullets=[
            ("Salto metrológico:", "pasar de monitorización informativa a medición certificada."),
            ("Validez ante auditoría:", "ahorro directo en sanciones, mermas y partes manuales."),
            ("Defensa de margen:", "nos separa de sensores baratos sin respaldo normativo."),
        ],
    )
    deck.add_card(
        s8,
        MARGIN_X_IN + 2 * (col_w + col_gap),
        2.20,
        col_w,
        h_cards,
        badge="ESCENARIO 03 · TRACCIÓN ORGÁNICA",
        title="Crecimiento Boca a Boca",
        accent_color=t.secondary,
        bullets=[
            ("Confianza gremial:", "los hosteleros confían más en otro restaurante que en un anuncio."),
            ("CAC decreciente:", "cada cliente satisfecho reduce el coste de captar al siguiente."),
            ("Foco en producto:", "exige instalación impecable y cero falsas alarmas."),
        ],
    )

    deck.add_callout_bar(
        s8,
        badge_text="VISIÓN ESTRATÉGICA",
        message=(
            "Ejecutar los bloques 01–04 este año nos coloca con empresa, producto certificado y clientes reales "
            "cuando cualquiera de estos tres vientos de cola acelere."
        ),
        accent_color=t.secondary,
        soft_fill=t.secondary_soft,
    )

    return deck.save(output_path)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Genera la presentación editable proximos_pasos.pptx."
    )
    parser.add_argument(
        "--theme",
        choices=["dark", "light", "both"],
        default="both",
        help="Tema visual: 'dark' (estilo canal), 'light' (ejecutivo claro) o 'both' (ambos).",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="",
        help="Ruta de salida personalizada (solo cuando --theme es dark o light).",
    )
    parser.add_argument(
        "--pip",
        action="store_true",
        help="Reserva recuadro LIVE CAM // PIP en esquina inferior derecha para vídeo.",
    )
    args = parser.parse_args()

    base_dir = Path(__file__).resolve().parent

    if args.theme == "both":
        out_dark = build_deck(base_dir / "proximos_pasos.pptx", "dark", reserve_pip=args.pip)
        out_light = build_deck(base_dir / "proximos_pasos_claro.pptx", "light", reserve_pip=args.pip)
        print(f"Generado (oscuro): {out_dark}")
        print(f"Generado (claro):  {out_light}")
    else:
        default_name = "proximos_pasos.pptx" if args.theme == "dark" else "proximos_pasos_claro.pptx"
        out_path = Path(args.output) if args.output else (base_dir / default_name)
        saved = build_deck(out_path, args.theme, reserve_pip=args.pip)
        print(f"Generado ({args.theme}): {saved}")


if __name__ == "__main__":
    main()

