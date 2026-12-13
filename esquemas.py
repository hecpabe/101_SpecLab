"""Estructuras de los dos documentos que genera SpecLab.

Las clases internas describen sus elementos. Los campos son obligatorios;
Pydantic comprueba los tipos, pero no la corrección del contenido generado.
"""
from pydantic import BaseModel


class PRD(BaseModel):
    """Documento de requisitos del producto."""

    class CasoUso(BaseModel):
        identificador: str
        nombre: str
        actor: str
        descripcion: str

    class HistoriaUsuario(BaseModel):
        identificador: str
        titulo: str
        caso_uso_asociado: str
        enunciado: str
        criterios_aceptacion: list[str]

    introduccion: str
    objetivos: list[str]
    casos_uso: list[CasoUso]
    historias_usuario: list[HistoriaUsuario]


class DocumentoTecnico(BaseModel):
    """Tecnologías y criterios de desarrollo propuestos para el producto."""

    class TecnologiaSeleccionada(BaseModel):
        nombre: str
        funcion: str
        justificacion: str
        estado: str

    class FuenteTecnica(BaseModel):
        fuente: str
        uso: str

    contexto_restricciones: str
    tecnologias: list[TecnologiaSeleccionada]
    organizacion_integracion: str
    reglas_desarrollo: list[str]
    fuentes: list[FuenteTecnica]
    decisiones_pendientes: list[str]
