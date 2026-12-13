"""Exportaciones deterministas desde datos validados: no requieren un LLM."""
import csv
import io


def prd_a_markdown(prd) -> str:
    """Renderiza un PRD validado como Markdown, siguiendo el formato de PRD.md."""
    lineas = [
        "# PRD",
        "",
        "## 1. Introducción",
        "",
        prd.introduccion,
        "",
        "## 2. Objetivos de la aplicación",
        "",
    ]
    lineas.extend(f"- {objetivo}" for objetivo in prd.objetivos)
    lineas.extend([
        "",
        "## 3. Casos de uso",
        "",
        "| Identificador | Nombre | Actor | Descripción |",
        "|---|---|---|---|",
    ])
    lineas.extend(
        f"| {cu.identificador} | {cu.nombre} | {cu.actor} | {cu.descripcion} |"
        for cu in prd.casos_uso
    )
    lineas.extend(["", "## 4. Historias de usuario"])
    for historia in prd.historias_usuario:
        lineas.extend([
            "",
            f"### {historia.identificador}. {historia.titulo}",
            "",
            f"**Caso de uso asociado:** {historia.caso_uso_asociado}.",
            "",
            historia.enunciado,
            "",
            "**Criterios de aceptación**",
            "",
        ])
        lineas.extend(f"- {criterio}" for criterio in historia.criterios_aceptacion)
    return "\n".join(lineas)


def documento_tecnico_a_markdown(documento) -> str:
    """Renderiza un documento técnico validado como Markdown, siguiendo docu_tech.md."""
    lineas = [
        "# Documento técnico",
        "",
        "## 1. Contexto y restricciones",
        "",
        documento.contexto_restricciones,
        "",
        "## 2. Tecnologías seleccionadas",
    ]
    for tecnologia in documento.tecnologias:
        lineas.extend([
            "",
            f"### {tecnologia.nombre}",
            "",
            f"**Estado:** {tecnologia.estado}.",
            "",
            f"**Función:** {tecnologia.funcion}",
            "",
            f"**Justificación:** {tecnologia.justificacion}",
        ])
    lineas.extend([
        "",
        "## 3. Organización e integración de componentes",
        "",
        documento.organizacion_integracion,
        "",
        "## 4. Reglas de desarrollo",
        "",
    ])
    lineas.extend(f"- {regla}" for regla in documento.reglas_desarrollo)
    lineas.extend([
        "",
        "## 5. Fuentes y decisiones pendientes",
        "",
    ])
    lineas.extend(f"- **{fuente.fuente}:** {fuente.uso}" for fuente in documento.fuentes)
    lineas.extend([
        "",
        "**Decisiones pendientes**",
        "",
    ])
    lineas.extend(f"- {decision}" for decision in documento.decisiones_pendientes)
    return "\n".join(lineas)


def _sanitizar_campo_csv(valor: str) -> str:
    """Antepone una comilla si el valor empieza por un carácter de fórmula (=, +, -, @)."""
    if valor and valor[0] in "=+-@":
        return f"'{valor}"
    return valor


def historias_a_csv(prd) -> str:
    """Exporta las historias de usuario del PRD a CSV, listo para importar en Jira."""
    buffer = io.StringIO()
    escritor = csv.writer(buffer, lineterminator="\n")
    escritor.writerow(["Summary", "Issue Type", "Description", "Labels"])
    for historia in prd.historias_usuario:
        resumen = f"{historia.identificador}. {historia.titulo}"
        criterios = "\n".join(f"- {c}" for c in historia.criterios_aceptacion)
        descripcion = (
            f"{historia.enunciado}\n\n"
            f"Caso de uso: {historia.caso_uso_asociado}\n\n"
            f"Criterios de aceptación:\n{criterios}"
        )
        escritor.writerow([
            _sanitizar_campo_csv(resumen),
            "Story",
            _sanitizar_campo_csv(descripcion),
            "speclab",
        ])
    return buffer.getvalue()
