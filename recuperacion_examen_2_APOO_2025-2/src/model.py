from dataclasses import dataclass, field
from typing import ClassVar


@dataclass
class UnidadPrivada:
    id: int
    nombre: str
    cuota_base: float
    etiquetas: list[str] = field(default_factory=list)

    def __post_init__(self):
        if not self.nombre.strip():
            raise ValueError("nombre vacío")

        if self.cuota_base <= 0:
            raise ValueError("valor debe ser > 0")

        self.etiquetas = [i.lower().strip() for i in self.etiquetas if i is not None and i.strip()]

    def cuota_con_descuento(self, pct: float) -> float:
        if not pct >= 0 or not pct <= 100:
            raise ValueError("pct fuera de rango")
        return self.cuota_base * (1 - pct/100)

@dataclass
class ServicioComun:
    id: int
    nombre: str
    tarifa: float

    def __post_init__(self):
        if not self.nombre.strip():
            raise ValueError("nombre vacío")

        if self.tarifa <= 0:
            raise ValueError("valor debe ser > 0")

class AdministracionPH:

    NOMBRE_MIN_LEN: ClassVar[int] = 1
    VALOR_MIN: ClassVar[float] = 0.01

    def __init__(self):
        self.unidades: list[UnidadPrivada] = []
        self.servicios: list[ServicioComun] = []

    def agregar_unidad(self, u: UnidadPrivada) -> None:
        if u.id in self.unidades:
            raise ValueError("id duplicado")
        self.unidades.append(u)

    def agregar_servicio(self, s: ServicioComun) -> None:
        if s.id in self.servicios:
            raise ValueError("id duplicado")
        self.servicios.append(s)

    def buscar_por_etiqueta(self, tag: str) -> list[UnidadPrivada]:
        tag = tag.lower()
        l1 = []
        for i in self.unidades:
            if i.etiquetas == tag:
                l1.append(i)
        return l1

    def mapa_valores(self) -> dict[str, float]:
        d = {}

        for i in self.servicios:
            d[i.nombre] = i.tarifa

        for j in self.unidades:
            d[j.nombre] = j.cuota_base

        return d

    def rotar_unidades(self, k: int) -> list[UnidadPrivada]:
        l1 = []
        l2 = []
        if k < 0:
            k = k*-1
        rotaciones = k % len(self.unidades)
        if k > 0:
            j = 0
            for i in range(rotaciones):
                j -= 1
                l1.append(self.unidades[j])
            for i in range(len(self.unidades)-rotaciones):
                l1.append(self.unidades[i])
            return l1

        elif k < 0:
            for i in range(rotaciones):
                l2.append(self.unidades[i])
            for j in range(len(l1)-rotaciones):
                l1.append(self.unidades[rotaciones+j])
            l1 += l2

        return l1

    def mover_unidad(self, id_unidad: int, nueva_pos: int) -> bool:
        if not nueva_pos <= len(self.unidades):
            return False
        check_id = False
        index = 0
        for i in self.unidades:
            if i.id == id_unidad:
                index += 1
                check_id = index
            index += 1
        if check_id:
            new = self.unidades.pop(check_id)
            self.unidades.insert(nueva_pos, new)
            return True
        return False

class LiquidacionCondominio:

    INTERES_MORA: ClassVar[float] = 0.05
    DESCUENTO_MAX: ClassVar[int] = 50

    def __init__(self,residente: str):
        self.residente = residente

    def __post_init__(self):
        if not self.residente.strip():
            ValueError("residente vacío")












