#!/usr/bin/env python3
"""
build_proximos_pasos_v2.py — Segunda presentación profundizada (`proximos_pasos_v2.pptx`)
que parte de la estructura de bloques de la primera e incorpora todas las métricas,
oferta «rompe mercado», canales B2B/Kickstarter, pacto 52/48 (250k€), ronda F&F (8k€ / 3,2%)
e hitos financieros 2027–2029 de la segunda hoja manuscrita.

Ejemplos:
  uv run python build_proximos_pasos_v2.py
  uv run python build_proximos_pasos_v2.py --theme light
"""

from __future__ import annotations

import argparse
from pathlib import Path

from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from slide_kit import (
    CONTENT_W_IN,
    FONT_MONO,
    MARGIN_X_IN,
    BlockDef,
    SlideDeck,
)


BLOCKS_V2: list[BlockDef] = [
    BlockDef(
        code="01",
        period="BASE + ARRANQUE",
        short_title="MVP y 4+4k€",
        summary=[
            "MVP probado en casa",
            "Empresa + dominio + hosting",
            "Arranque: 4k + 4k € socios",
        ],
    ),
    BlockDef(
        code="02",
        period="DIC – FEB",
        short_title="25 uds y Pilotos",
        summary=[
            "Tirada certif. (~25 uds)",
            "Pilotos gratis 1 semana",
            "Prospección + Plan negocio",
        ],
    ),
    BlockDef(
        code="03",
        period="MAR – ABR",
        short_title="Oferta y Canales",
        summary=[
            "Preventa 100€/año SIEMPRE",
            "APPCC, DDD, frío y comedores",
            "Garantía + Real Decreto",
        ],
    ),
    BlockDef(
        code="04",
        period="MAY – JUN",
        short_title="250k€ y F&F 8k",
        summary=[
            "Valor 250k€ (JM 52% / JJ 48%)",
            "F&F: 8k€ = 3,2% (1,6% c/u)",
            "Tickets 1k€ + doblar preventa",
        ],
    ),
    BlockDef(
        code="05",
        period="FIN '27 – '29",
        short_title="Escala 480k€",
        summary=[
            "Fin '27: 1.200 uds (116k€)",
            "Jornada reducida (~50k c/u)",
            "Fin '28/'29: 480k€ (dejar curro)",
        ],
    ),
    BlockDef(
        code="06",
        period="B2C + FUTURO",
        short_title="Hogar y Baliza",
        summary=[
            "Kickstarter enfocado a hogar",
            "Normativa IoT → Baliza",
            "Certificar temp. + boca a boca",
        ],
    ),
]


def build_deck_v2(output_path: Path, theme_name: str = "dark", reserve_pip: bool = False) -> Path:
    deck = SlideDeck(
        title="Plan de Negocio y Hoja de Ruta v2: De Prototipo a Escala",
        subtitle="Modelo «rompe mercado», canales prescriptores, valoración 250k €, ronda F&F (3,2%) y metas 2027–2029",
        author="Jose",
        footer_label="HOJA DE RUTA V2 (PROFUNDIZADA)  ·  ESTRATEGIA, OFERTA Y METAS FINANCIERAS",
        blocks=BLOCKS_V2,
        theme=theme_name,
        reserve_pip=reserve_pip,
    )
    t = deck.theme

    col_gap = 0.22
    col_w3 = (CONTENT_W_IN - 2 * col_gap) / 3
    col_w2 = (CONTENT_W_IN - 0.28) / 2

    # =========================================================================
    # SLIDE 1 — Portada + Mapa Anual v2 (Con cifras aterrizadas)
    # =========================================================================
    deck.add_cover_roadmap_slide(
        kicker="VERSIÓN 2  ·  PLAN CUANTIFICADO",
        transversal_badge="ESCALERA DE VALOR Y VIDA DE LOS SOCIOS  //  DEL ARRANQUE A DEDICACIÓN EXCLUSIVA",
        transversal_steps=[
            "Arranque: 4k+4k €",
            "Preventa 100€/año",
            "Valor 250k (F&F 8k/3,2%)",
            "Fin '27: 1.200 uds (Jornada red.)",
            "Fin '28/'29: 480k€ (Dejar empleo)",
        ],
        notes=(
            "Esta segunda versión mantiene el mismo esqueleto de 6 bloques, pero sustituye casi todos los "
            "interrogantes del primer borrador por decisiones concretas de precio, canales, reparto societario y metas de facturación."
        ),
    )

    # =========================================================================
    # SLIDE 2 — Bloque 01: Base Técnica + Arranque Operativo de la Franja de 6 Meses
    # =========================================================================
    s2 = deck.add_content_slide(
        active_block_idx=0,
        kicker="BLOQUE 01  //  QUÉ LLEVAMOS + PRIMER TRAMO OPERATIVO",
        title="Base técnica construida y arranque formal (4k + 4k €)",
        subtitle="Unimos el MVP ya validado en casa con la infraestructura mínima de empresa y caja inicial",
        notes=(
            "Al punto de partida técnico le sumamos ahora el primer cajón de tu línea temporal de 6 meses: "
            "montar estructura básica (empresa, dominio y hosting) respaldada por una aportación inicial simétrica de 4.000 + 4.000 euros."
        ),
    )

    deck.add_card(
        s2,
        MARGIN_X_IN,
        2.20,
        col_w3,
        3.68,
        badge="01 · ACTIVO CONSTRUIDO",
        title="MVP y Testing en Casa",
        accent_color=t.secondary,
        bullets=[
            ("Hardware + Diseño:", "prototipo físico ensamblado y validado en domicilio."),
            ("Infra y Stack:", "plataforma de recepción de datos y alertas ya operativa."),
            ("Inversión previa:", "600 € en materiales directos más horas de desarrollo."),
        ],
    )
    deck.add_card(
        s2,
        MARGIN_X_IN + col_w3 + col_gap,
        2.20,
        col_w3,
        3.68,
        badge="02 · MES 1 DEL CRONOGRAMA",
        title="Empresa + Dominio + Hosting",
        accent_color=t.accent,
        bullets=[
            ("Identidad lista:", "registro de dominio, correo corporativo y hosting productivo."),
            ("Base societaria:", "preparar el paraguas legal desde el inicio del bloque semestral."),
            ("Imagen profesional:", "imprescindible antes de visitar consultoras y restaurantes."),
        ],
    )
    deck.add_card(
        s2,
        MARGIN_X_IN + 2 * (col_w3 + col_gap),
        2.20,
        col_w3,
        3.68,
        badge="03 · TESORERÍA FUNDACIONAL",
        title="Caja de Arranque: 4 + 4 mil €",
        accent_color=t.warning,
        bullets=[
            ("Aportación simétrica:", "4.000 € JM + 4.000 € JJ = 8.000 € de pulmón inicial."),
            ("Destino directo:", "financiar tirada de certificación, trámites y primeros pilotos."),
            ("Reserva prevista:", "otros 4k + 4k € contemplados si surgen nuevos gastos al cierre."),
        ],
    )

    deck.add_callout_bar(
        s2,
        badge_text="ARRANQUE 8.000 €",
        message=(
            "Con 4k + 4k € aportados por los socios financiamos el semestre inicial sin depender de terceros desde el día uno."
        ),
        accent_color=t.secondary,
        soft_fill=t.secondary_soft,
    )

    # =========================================================================
    # SLIDE 3 — Bloque 02: Dic–Feb — Tirada de 25 uds reutilizada en Pilotos de 1 Semana
    # =========================================================================
    s3 = deck.add_content_slide(
        active_block_idx=1,
        kicker="BLOQUE 02  //  DICIEMBRE – FEBRERO: VALIDACIÓN Y LOTE DE CERTIFICAR",
        title="La jugada maestra de las ~25 unidades: certificar y rotar pilotos",
        subtitle="Convertir el coste de la tirada de certificación en una máquina rotativa de pruebas gratuitas de 1 semana",
        notes=(
            "En la segunda hoja conectas con una flecha '25??? Tirada Certif -> Usar para Pruebas Piloto 1 semana'. "
            "Es una idea brillante porque esos equipos no se quedan muertos en una estantería: rotándolos cada semana pueden validar decenas de locales."
        ),
    )

    # Tres KPIs arriba + 2 tarjetas debajo
    kpi_w = (CONTENT_W_IN - 2 * col_gap) / 3
    deck.add_stat_box(
        s3,
        MARGIN_X_IN,
        2.16,
        kpi_w,
        1.22,
        kicker="LOTE PRE-SERIE",
        value="~25 uds ???",
        caption="Tirada corta destinada a laboratorio y calle.",
        accent_color=t.purple,
        value_font_size=20,
    )
    deck.add_stat_box(
        s3,
        MARGIN_X_IN + kpi_w + col_gap,
        2.16,
        kpi_w,
        1.22,
        kicker="GANCHO DE ENTRADA",
        value="Piloto 1 Semana",
        caption="Instalación sin compromiso en el restaurante.",
        accent_color=t.accent,
        value_font_size=19,
    )
    deck.add_stat_box(
        s3,
        MARGIN_X_IN + 2 * (kpi_w + col_gap),
        2.16,
        kpi_w,
        1.22,
        kicker="CAPACIDAD DE ROTACIÓN",
        value="60–80 locales/mes",
        caption="Rotando ~20 uds de demo cada 7 días.",
        accent_color=t.secondary,
        value_font_size=18.5,
    )

    deck.add_card(
        s3,
        MARGIN_X_IN,
        3.56,
        col_w2,
        2.34,
        badge="DOBLE RETORNO DE LA TIRADA",
        title="De gasto de homologación a herramienta comercial",
        accent_color=t.purple,
        bullet_font_size=10.8,
        bullets=[
            ("Unidades de ensayo:", "cubren las muestras exigidas para superar la certificación."),
            ("Pool de pruebas piloto:", "el resto del lote rota 1 semana por cliente potencial."),
            ("Cierre por uso real:", "cuando el hostelero ve sus cámaras en el móvil 7 días, cuesta quitarlo."),
        ],
    )
    deck.add_card(
        s3,
        MARGIN_X_IN + col_w2 + 0.28,
        3.56,
        col_w2,
        2.34,
        badge="VALIDACIÓN DE CAMPO Y PLAN",
        title="Familia, Restaurantes y Plan de Negocio",
        accent_color=t.accent,
        bullet_font_size=10.8,
        bullets=[
            ("Testing cercano (familia):", "pulir autoinstalación y alertas antes de dejar pilotos en bares."),
            ("Prospección directa:", "medir cuántos pilotos de 1 semana convierten a preventa pagada."),
            ("Plan de negocio cerrado:", "con tasa real de conversión piloto → cliente."),
        ],
    )

    deck.add_callout_bar(
        s3,
        badge_text="TIRADA = VENTAS",
        message=(
            "La tirada de ~25 unidades cumple doble misión: desbloquea la homologación técnica y alimenta "
            "las pruebas piloto de 1 semana sin fabricar stock extra."
        ),
        accent_color=t.purple,
        soft_fill=t.purple_soft,
    )

    # =========================================================================
    # SLIDE 4 — Bloque 03 (Parte A): Dispositivo Económico "Rompe Mercado"
    # =========================================================================
    s4 = deck.add_content_slide(
        active_block_idx=2,
        kicker="BLOQUE 03 (PARTE 1)  //  ESTRATEGIA DE PRECIOS «ROMPE MERCADO»",
        title="Oferta «Rompe Mercado»: Preventa vitalicia vs Precio a 6 meses",
        subtitle="Eliminar toda fricción de entrada combinando precio anual redondo, garantía total y argumento normativo",
        notes=(
            "Aquí plasmamos el bloque central de tu nueva hoja: posicionarnos con un dispositivo económico rompe-mercado. "
            "En preventa: 100 euros al año para siempre sin cuota de alta. A los 6 meses: 50 euros de entrada más 100 al año. "
            "Y matamos el miedo al retraso con garantía de devolución íntegra."
        ),
    )

    deck.add_card(
        s4,
        MARGIN_X_IN,
        2.20,
        col_w3,
        3.68,
        badge="OFERTA LANZAMIENTO · PREVENTA",
        title="100 € / año SIEMPRE",
        accent_color=t.secondary,
        bullets=[
            ("0 € pago inicial:", "eliminamos la barrera del coste del dispositivo en preventa."),
            ("Precio congelado de por vida:", "«100 €/año siempre» premia al que confía primero."),
            ("Cupo acotado (~80 disp.):", "genera urgencia real y protege el margen futuro."),
            ("Cobro por adelantado:", "financia tesorería antes de escalar fabricación."),
        ],
    )
    deck.add_card(
        s4,
        MARGIN_X_IN + col_w3 + col_gap,
        2.20,
        col_w3,
        3.68,
        badge="TARIFA ESTÁNDAR · A LOS 6 MESES",
        title="50 € alta + 100 € / año",
        accent_color=t.accent,
        bullets=[
            ("50 € pago inicial:", "cubre el coste de fabricación del hardware entregado."),
            ("100 € / año suscripción:", "ingreso anual limpio (~8,3 €/mes) de altísima retención."),
            ("Ancla comercial perfecta:", "hace que entrar hoy en preventa ahorre 50 € directos."),
            ("Escalable en volumen:", "tarifa competitiva frente a soluciones industriales caras."),
        ],
    )
    deck.add_card(
        s4,
        MARGIN_X_IN + 2 * (col_w3 + col_gap),
        2.20,
        col_w3,
        3.68,
        badge="CONFIANZA + ARGUMENTARIO LEGAL",
        title="Garantía y Real Decreto",
        accent_color=t.warning,
        bullets=[
            ("Garantía anti-retraso:", "devolución del 100% si nos retrasamos en la entrega/certificación."),
            ("Guía de venta:", "guion estructurado para rebatir objeciones en 5 minutos."),
            ("Normativa / Real Decreto:", "apoyar la venta en la obligación legal vigente de control térmico."),
        ],
    )

    deck.add_callout_bar(
        s4,
        badge_text="CERO RIESGO CLIENTE",
        message=(
            "Piloto 1 semana gratis + 100 €/año para siempre + Garantía de devolución si hay retraso = "
            "propuesta casi imposible de rechazar para un hostelero."
        ),
        accent_color=t.secondary,
        soft_fill=t.secondary_soft,
    )

    # =========================================================================
    # SLIDE 5 — Bloque 03 (Parte B): Canales Prescriptores B2B y Sprint Comercial
    # =========================================================================
    s5 = deck.add_content_slide(
        active_block_idx=2,
        kicker="BLOQUE 03 (PARTE 2)  //  CANALES MULTIPLICADORES Y PRESCRIPTORES B2B",
        title="No ir solo puerta a puerta: quién ya entra hoy en las cocinas",
        subtitle="Cuatro aliados B2B que multiplican la distribución + 1 mes de sprint comercial enfocado",
        notes=(
            "En vez de depender solo de visitas frías local a local, tu hoja identifica cuatro canales que ya tienen "
            "la confianza del restaurante: consultoras APPCC (dándoles un dashboard propio), empresas de control de plagas DDD, "
            "instaladores de frío industrial y comedores colectivos."
        ),
    )

    grid_gap_x = 0.24
    grid_gap_y = 0.18
    gw = (CONTENT_W_IN - grid_gap_x) / 2
    gh = (3.68 - grid_gap_y) / 2

    deck.add_card(
        s5,
        MARGIN_X_IN,
        2.20,
        gw,
        gh,
        badge="CANAL ESTRELLA · SEGURIDAD ALIMENTARIA",
        title="Consultoras APPCC (+ Dashboard Específico)",
        accent_color=t.accent,
        bullet_font_size=10.8,
        bullets=[
            ("Panel multi-cliente:", "crearles una vista donde supervisen todos sus restaurantes asesorados."),
            ("Efecto multiplicador:", "1 consultora convencida puede prescribir 30–100 locales de golpe."),
        ],
    )
    deck.add_card(
        s5,
        MARGIN_X_IN + gw + grid_gap_x,
        2.20,
        gw,
        gh,
        badge="CANAL RECURRENTE EN LOCAL",
        title="Empresas Control de Plagas (DDD)",
        accent_color=t.secondary,
        bullet_font_size=10.8,
        bullets=[
            ("Visita periódica asegurada:", "ya entran obligatoriamente en bares, hoteles y obradores."),
            ("Venta cruzada natural:", "añaden valor digital a su cuota sanitaria con comisión o marca blanca."),
        ],
    )
    deck.add_card(
        s5,
        MARGIN_X_IN,
        2.20 + gh + grid_gap_y,
        gw,
        gh,
        badge="CANAL TÉCNICO DE CONFIANZA",
        title="Instaladores de Frío Industrial",
        accent_color=t.purple,
        bullet_font_size=10.8,
        bullets=[
            ("Detección preventiva:", "nuestras alertas les avisan antes de que una cámara rompa compresor."),
            ("Instalación inmediata:", "dejan el sensor puesto en cada mantenimiento o cámara nueva."),
        ],
    )
    deck.add_card(
        s5,
        MARGIN_X_IN + gw + grid_gap_x,
        2.20 + gh + grid_gap_y,
        gw,
        gh,
        badge="CUENTAS DE MAYOR VOLUMEN",
        title="Comedores + «1 Mes de Comercial»",
        accent_color=t.warning,
        bullet_font_size=10.8,
        bullets=[
            ("Comedores colectivos:", "colegios, residencias y cáterings con exigencia normativa estricta."),
            ("1 mes intensivo comercial:", "bloque dedicado en exclusiva a cerrar estos acuerdos y preventas."),
        ],
    )

    deck.add_callout_bar(
        s5,
        badge_text="DASHBOARD APPCC",
        message=(
            "Construir el dashboard específico para consultoras APPCC convierte a los auditores sanitarios en nuestra propia fuerza de ventas."
        ),
        accent_color=t.accent,
        soft_fill=t.accent_soft,
    )

    # =========================================================================
    # SLIDE 6 — Bloque 04 (Parte A): Valoración Fundacional 250.000 € y Pacto 52/48
    # =========================================================================
    s6 = deck.add_content_slide(
        active_block_idx=3,
        kicker="BLOQUE 04 (PARTE 1)  //  RESPUESTA A «¿VALOR EMPRESA?» Y PACTO DE SOCIOS",
        title="Valoración racionalizada en 250.000 € y reparto JM 52% / JJ 48%",
        subtitle="Fórmula transparente basada en aportación de la idea inicial más dos años de trabajo comprometido",
        notes=(
            "Aquí queda resuelta con total elegancia matemática la gran incógnita del primer PDF. "
            "10.000 euros por la idea aportada por JM, más 120.000 euros de trabajo en 2026 y 120.000 en 2027 suman 250.000 euros. "
            "Eso clava el reparto en 52% JM (130k) y 48% JJ (120k)."
        ),
    )

    # 4 cajas numéricas arriba + explicación societaria debajo
    w4 = (CONTENT_W_IN - 3 * 0.18) / 4
    deck.add_stat_box(
        s6,
        MARGIN_X_IN,
        2.16,
        w4,
        1.32,
        kicker="IDEA INICIAL (JM)",
        value="10.000 €",
        caption="Reconocimiento al concepto y prototipo semilla.",
        accent_color=t.purple,
        value_font_size=19,
    )
    deck.add_stat_box(
        s6,
        MARGIN_X_IN + (w4 + 0.18),
        2.16,
        w4,
        1.32,
        kicker="TRABAJO AÑO '26",
        value="120.000 €",
        caption="60k € JM + 60k € JJ de dedicación anual.",
        accent_color=t.accent,
        value_font_size=19,
    )
    deck.add_stat_box(
        s6,
        MARGIN_X_IN + 2 * (w4 + 0.18),
        2.16,
        w4,
        1.32,
        kicker="TRABAJO AÑO '27",
        value="120.000 €",
        caption="60k € JM + 60k € JJ comprometidos (vesting).",
        accent_color=t.accent,
        value_font_size=19,
    )
    deck.add_stat_box(
        s6,
        MARGIN_X_IN + 3 * (w4 + 0.18),
        2.16,
        w4,
        1.32,
        kicker="VALORACIÓN BASE TOTAL",
        value="250.000 €",
        caption="Base exacta para socios y ronda F&F.",
        accent_color=t.warning,
        value_font_size=20,
    )

    deck.add_card(
        s6,
        MARGIN_X_IN,
        3.66,
        col_w2,
        2.24,
        badge="REPARTO MATEMÁTICO EXACTO",
        title="JM 52% (130k €)  ·  JJ 48% (120k €)",
        accent_color=t.secondary,
        bullet_font_size=10.8,
        bullets=[
            ("Cero arbitrariedad:", "130.000 € / 250.000 € = 52,0% para JM; 120.000 € / 250.000 € = 48,0% para JJ."),
            ("Vinculado a trabajo '26–'27:", "permite ligar las participaciones a permanencia real (vesting de 2 años)."),
        ],
    )
    deck.add_card(
        s6,
        MARGIN_X_IN + col_w2 + 0.28,
        3.66,
        col_w2,
        2.24,
        badge="CAJA APORTADA POR LOS SOCIOS",
        title="4 + 4 mil € Arranque  |  4 + 4 mil € Cierre",
        accent_color=t.warning,
        bullet_font_size=10.8,
        bullets=[
            ("8.000 € iniciales (4k + 4k):", "liquidez inmediata puesta a partes iguales para arrancar."),
            ("8.000 € contingentes (4k + 4k):", "previstos para cubrir «nuevos gastos» o cierre de certificaciones."),
        ],
    )

    deck.add_callout_bar(
        s6,
        badge_text="VALOR = 250.000 €",
        message=(
            "Valorar la compañía en 250k € resuelve de golpe el Pacto de Socios (52% / 48%) y sirve de referencia limpia para la entrada de F&F."
        ),
    )

    # =========================================================================
    # SLIDE 7 — Bloque 04 (Parte B): Ronda F&F (8k € = 3,2%) + Embajadores F&F&F
    # =========================================================================
    s7 = deck.add_content_slide(
        active_block_idx=3,
        kicker="BLOQUE 04 (PARTE 2)  //  ESTRUCTURA EXACTA DE LA RONDA F&F Y PREVENTA",
        title="Ronda F&F: 8.000 € por el 3,2% + incentivo «doblar preventa»",
        subtitle="Convertimos a los pequeños partícipes cercanos en embajadores comerciales con riesgo acotado",
        notes=(
            "En vez del '10 mil -> 1% ??' tentativo de la primera hoja, aquí la matemática cuadra al céntimo con los 250k de valoración: "
            "8.000 euros equivalen exactamente al 3,2% (1,6% cede cada socio). Además incorporas tickets de 1.000 euros "
            "y premiar doblando lo que consigan pre-vender, limitando la preventa reducida a unos 80 dispositivos."
        ),
    )

    deck.add_card(
        s7,
        MARGIN_X_IN,
        2.20,
        col_w3,
        3.68,
        badge="MATEMÁTICA DE LA RONDA",
        title="8.000 € = 3,2% Equity",
        accent_color=t.secondary,
        bullets=[
            ("Valoración coherente:", "8.000 € / 250.000 € equivale exactamente a un 3,2% de la sociedad."),
            ("Dilución simétrica:", "repartir 1,6% cada socio (JM pasa a 50,4% y JJ a 46,4%)."),
            ("Tickets de 1.000 €:", "hasta 8 participaciones sencillas para familia, amigos y aliados."),
        ],
    )
    deck.add_card(
        s7,
        MARGIN_X_IN + col_w3 + col_gap,
        2.20,
        col_w3,
        3.68,
        badge="MECÁNICA F&F&F (EMBAJADORES)",
        title="Doblar lo que Pre-vendan",
        accent_color=t.warning,
        bullets=[
            ("Inversor que abre puertas:", "si un partícipe trae restaurantes en preventa, doblamos su beneficio/incentivo."),
            ("Smart money cercano:", "ideal para amigos con contactos en hostelería, frío o franquicias."),
            ("Alineación total:", "ganan ellos y ganamos tracción comercial desde el minuto uno."),
        ],
    )
    deck.add_card(
        s7,
        MARGIN_X_IN + 2 * (col_w3 + col_gap),
        2.20,
        col_w3,
        3.68,
        badge="CONTROL DE CUPO Y MARGEN",
        title="Límite: ~80 Disp. Reducidos",
        accent_color=t.accent,
        bullets=[
            ("Tope promocional:", "limitar la venta a precio reducido (100 €/año sin alta) a ~80 equipos."),
            ("80 uds × 100 € = 8.000 €:", "genera otros 8.000 € de caja limpia por ventas reales."),
            ("Protección de tarifa:", "a partir del equipo 81 o mes 6 entra la tarifa completa (50 + 100 €)."),
        ],
    )

    deck.add_callout_bar(
        s7,
        badge_text="CAP TABLE LIMPIA",
        message=(
            "Tras la ronda F&F del 3,2%, los fundadores retienen el 96,8% de la empresa sumando 8k € de inversión + 8k € de socios + preventas."
        ),
        accent_color=t.secondary,
        soft_fill=t.secondary_soft,
    )

    # =========================================================================
    # SLIDE 8 — Bloque 05 (Parte A): Test de Estrés al Mes 6 + Hito Fin '27
    # =========================================================================
    s8 = deck.add_content_slide(
        active_block_idx=4,
        kicker="BLOQUE 05 (PARTE 1)  //  CONTROL DE CAJA A 6 MESES E HITO FIN DE 2027",
        title="Del control de caja al mes 6 hasta los 1.200 equipos a fin de 2027",
        subtitle="Vigilar la tesorería en el valle inicial y escalar hasta permitir jornada reducida de ambos socios",
        notes=(
            "Arriba a la derecha en tu hoja haces la pregunta que todo buen fundador se hace: "
            "¿Cuánto dinero falta si llegamos al final de los 6 meses con pocos clientes? "
            "Y abajo marcas el primer gran hito de negocio a final de 2027: 1.200 dispositivos, 116.000 euros y pasar a jornada reducida."
        ),
    )

    deck.add_card(
        s8,
        MARGIN_X_IN,
        2.20,
        col_w2,
        3.68,
        badge="PREGUNTA DE TESORERÍA · MES 6",
        title="¿Cuánto $ falta al mes 6 con «pocos» clientes?",
        accent_color=t.warning,
        bullets=[
            ("Escenario conservador:", "medir gasto fijo mensual (hosting, SIMs/IoT, gestoría, certificaciones)."),
            ("Colchón disponible:", "8k € arranque + 8k € F&F + 8k € cierre contingente = hasta 24.000 €."),
            ("Punto de equilibrio bajo:", "sin sueldos fijos iniciales, unas decenas de preventas cubren la nube y estructura."),
            ("Regla de disciplina:", "no escalar compras grandes de stock hasta validar rotación de las 25 uds."),
        ],
    )
    deck.add_card(
        s8,
        MARGIN_X_IN + col_w2 + 0.28,
        2.20,
        col_w2,
        3.68,
        badge="HITO FIN '27 · PRIMER SALTO VITAL",
        title="1.200 Dispositivos → Jornada Reducida",
        accent_color=t.accent,
        bullets=[
            ("Parque activo:", "alcanzar 1.200 dispositivos instalados y renovando cuota."),
            ("Facturación objetivo:", "58.000 € × 2 = 116.000 € anuales (combinando renovaciones y altas)."),
            ("Valor del 3,2% F&F:", "la participación F&F ya respalda un negocio con +100k € recurrentes."),
            ("Impacto personal:", "permite pasar a JORNADA REDUCIDA (~50.000 € cada socio)."),
        ],
    )

    deck.add_callout_bar(
        s8,
        badge_text="FIN '27: 1.200 UDS",
        message=(
            "1.200 dispositivos (~25–30 consultoras/rutas B2B activas) generan ~116k € y liberan medio día laboral a cada fundador para acelerar."
        ),
        accent_color=t.accent,
        soft_fill=t.accent_soft,
    )

    # =========================================================================
    # SLIDE 9 — Bloque 05 (Parte B): Hito Fin '28 -> Fin '29 (+3.600 disp. y Dejar Empleo)
    # =========================================================================
    s9 = deck.add_content_slide(
        active_block_idx=4,
        kicker="BLOQUE 05 (PARTE 2)  //  ESCALADO 2028 – 2029: INDEPENDENCIA FINANCIERA",
        title="Hito Fin '28 → Fin '29: +3.600 equipos, 480k € y dejar el empleo",
        subtitle="El efecto bola de nieve de un ingreso anual recurrente (100 €/año) con baja tasa de cancelación",
        notes=(
            "Aquí vemos la potencia del modelo de suscripción anual que has diseñado. "
            "Sumando 3.600 dispositivos en 2028 nos plantamos en 4.800 unidades acumuladas rumbo a fin de 2029: "
            "480.000 euros anuales recurrentes, lo que permite dejar el trabajo por cuenta ajena con unos 200.000 euros por socio."
        ),
    )

    # Tres grandes bloques conectados con flechas para visualizar la escalera '26 -> '27 -> '28/'29
    step_w = (CONTENT_W_IN - 2 * 0.44) / 3
    deck.add_card(
        s9,
        MARGIN_X_IN,
        2.22,
        step_w,
        3.62,
        badge="FASE 1 · LANZAMIENTO '26",
        title="80 → 300 disp.",
        accent_color=t.secondary,
        bullet_font_size=10.5,
        bullets=[
            ("Foco:", "certificar, cerrar pilotos de 1 semana y agotar cupo de preventa."),
            ("Ingresos:", "primeros 8k–30k € que validan retención y canales APPCC/DDD."),
            ("Dedicación:", "compatible con empleo actual."),
        ],
    )
    deck.add_arrow(s9, MARGIN_X_IN + step_w + 0.08, 3.88, 0.28, 0.26, fill_color=t.accent)

    x_s2 = MARGIN_X_IN + step_w + 0.44
    deck.add_card(
        s9,
        x_s2,
        2.22,
        step_w,
        3.62,
        badge="FASE 2 · HITO FIN '27",
        title="1.200 disp. (116k €)",
        accent_color=t.accent,
        bullet_font_size=10.5,
        bullets=[
            ("Facturación:", "58 mil × 2 = 116.000 € de negocio recurrente consolidado."),
            ("Tracción B2B:", "canales prescriptores aportando altas cada mes."),
            ("Hito vital:", "JORNADA REDUCIDA (~50k € c/uno)."),
        ],
    )
    deck.add_arrow(s9, x_s2 + step_w + 0.08, 3.88, 0.28, 0.26, fill_color=t.purple)

    x_s3 = x_s2 + step_w + 0.44
    deck.add_card(
        s9,
        x_s3,
        2.22,
        step_w,
        3.62,
        badge="FASE 3 · FIN '28 → FIN '29",
        title="+3.600 disp. → 480k €",
        accent_color=t.purple,
        bullet_font_size=10.5,
        bullets=[
            ("Parque acumulado:", "~4.800 dispositivos generando 480.000 € anuales."),
            ("Valor / Retorno:", "escala 20% + 20% × 4 (~400k €) de creación patrimonial."),
            ("Hito vital:", "DEJO TRABAJO (~200.000 € c/uno)."),
        ],
    )

    deck.add_callout_bar(
        s9,
        badge_text="META 480K € ARR",
        message=(
            "La recurrencia anual acumula clientes: cada año sumas las nuevas altas encima de la base que renueva sus 100 €/año."
        ),
        accent_color=t.purple,
        soft_fill=t.purple_soft,
    )

    # =========================================================================
    # SLIDE 10 — Bloque 06: Vía Paralela Kickstarter (Hogar) + Escenarios Futuros
    # =========================================================================
    s10 = deck.add_content_slide(
        active_block_idx=5,
        kicker="BLOQUE 06  //  LÍNEA PARALELA B2C (KICKSTARTER) Y CATALIZADORES FUTUROS",
        title="Spin-off Hogar en Kickstarter y vientos de cola regulatorios",
        subtitle="Separar la marca/formato doméstico del canal profesional B2B y aprovechar el viento normativo",
        notes=(
            "Cerramos integrando la esquina superior izquierda de tu nueva hoja (Kickstarter enfocado al hogar, con servicios y forma distintos) "
            "junto con los tres grandes catalizadores estratégicos de medio plazo."
        ),
    )

    deck.add_card(
        s10,
        MARGIN_X_IN,
        2.20,
        gw,
        gh,
        badge="NUEVA VÍA B2C · CROWDFUNDING",
        title="Kickstarter Enfocado al Hogar",
        accent_color=t.purple,
        bullet_font_size=10.8,
        bullets=[
            ("Producto diferenciado:", "servicios, estética y formato distintos al modelo industrial B2B."),
            ("Financiación sin dilución:", "campaña pre-pagada para neveras domésticas, segundas residencias o vino."),
        ],
    )
    deck.add_card(
        s10,
        MARGIN_X_IN + gw + grid_gap_x,
        2.20,
        gw,
        gh,
        badge="VIENTO DE COLA REGULATORIO",
        title="Real Decreto Hoy → «Efecto Baliza IoT» Mañana",
        accent_color=t.warning,
        bullet_font_size=10.8,
        bullets=[
            ("Corto plazo:", "usar la normativa / Real Decreto actual como palanca en la guía de venta."),
            ("Medio plazo:", "si exigen telemetría conectada obligatoria (tipo baliza), explota el mercado."),
        ],
    )
    deck.add_card(
        s10,
        MARGIN_X_IN,
        2.20 + gh + grid_gap_y,
        gw,
        gh,
        badge="BARRERA TÉCNICA PREMIUM",
        title="Certificar Temperatura Oficialmente",
        accent_color=t.accent,
        bullet_font_size=10.8,
        bullets=[
            ("Salto metrológico:", "pasar de alerta preventiva a registro certificado válido ante inspección."),
            ("Mayor ticket en cuentas grandes:", "abre puertas de comedores, cadenas, farmacia y logística fría."),
        ],
    )
    deck.add_card(
        s10,
        MARGIN_X_IN + gw + grid_gap_x,
        2.20 + gh + grid_gap_y,
        gw,
        gh,
        badge="CRECIMIENTO COMPUESTO",
        title="Boca a Boca + Red de Prescriptores",
        accent_color=t.secondary,
        bullet_font_size=10.8,
        bullets=[
            ("Doble motor orgánico:", "recomendación entre hosteleros + cartera de consultoras APPCC y DDD."),
            ("CAC mínimo:", "es la llave para pasar de 1.200 a +4.800 dispositivos sin disparar gasto en anuncios."),
        ],
    )

    deck.add_callout_bar(
        s10,
        badge_text="HOJA DE RUTA CERRADA",
        message=(
            "Todo encaja en una misma tesis: hardware económico + recurrencia anual + prescriptores B2B = camino realista a 480k €."
        ),
        accent_color=t.secondary,
        soft_fill=t.secondary_soft,
    )

    return deck.save(output_path)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Genera la segunda presentación profundizada proximos_pasos_v2.pptx."
    )
    parser.add_argument(
        "--theme",
        choices=["dark", "light", "both"],
        default="both",
        help="Tema visual: 'dark', 'light' o 'both'.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="",
        help="Ruta de salida personalizada (cuando --theme es dark o light).",
    )
    parser.add_argument(
        "--pip",
        action="store_true",
        help="Reserva recuadro LIVE CAM // PIP en esquina inferior derecha.",
    )
    args = parser.parse_args()

    base_dir = Path(__file__).resolve().parent

    if args.theme == "both":
        out_dark = build_deck_v2(base_dir / "proximos_pasos_v2.pptx", "dark", reserve_pip=args.pip)
        out_light = build_deck_v2(base_dir / "proximos_pasos_v2_claro.pptx", "light", reserve_pip=args.pip)
        print(f"Generado v2 (oscuro): {out_dark}")
        print(f"Generado v2 (claro):  {out_light}")
    else:
        default_name = "proximos_pasos_v2.pptx" if args.theme == "dark" else "proximos_pasos_v2_claro.pptx"
        out_path = Path(args.output) if args.output else (base_dir / default_name)
        saved = build_deck_v2(out_path, args.theme, reserve_pip=args.pip)
        print(f"Generado v2 ({args.theme}): {saved}")


if __name__ == "__main__":
    main()
