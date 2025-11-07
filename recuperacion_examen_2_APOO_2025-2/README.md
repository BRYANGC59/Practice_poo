# Examen — APOO

## Caso: Administración de Propiedad Horizontal (PH)

**Tiempo:** 105 minutos  
**Lenguaje:** Python 3.12+  
**Indicaciones generales:**

* Usa **type hints** en todas las clases y métodos públicos.
* Emplea **constantes** con `ClassVar` cuando aplique (ver requisitos de cada clase).
* Los **mensajes de error** deben ser **EXACTOS** (ver más abajo).
* La implementacion se debe de hacer en el archivo `model.py`

---

## Enunciado del problema

La copropiedad **“Altos del Bosque PH”** gestiona unidades privadas (apartamentos/locales) y servicios comunes (salón social, parqueaderos de visitantes, canchas, etc.). Cada mes se liquida a los residentes la **cuota de administración** de su unidad y los **servicios adicionales** que hayan usado (p. ej., alquiler del salón social).

Se solicita modelar el dominio con **cuatro clases**:

### 1) `UnidadPrivada` (usar `@dataclass`)

* **Atributos:**

  * `id: int`
  * `nombre: str` (ej.: `"Apto 301 - Torre A"`)
  * `cuota_base: float` (valor mensual)
  * `etiquetas: list[str]` (características normalizadas; p. ej.: `["torre-a", "parqueadero", "mascotas"]`)
* **Invariantes** (validar en `__post_init__`):

  * `nombre.strip()` **no** puede ser vacío → `ValueError("nombre vacío")`
  * `cuota_base` **> 0** → `ValueError("valor debe ser > 0")`
  * `etiquetas` debe normalizarse: minúsculas, sin `None`, sin cadenas vacías, sin espacios sobrantes
* **Método de cálculo (no muta estado):**

  * `cuota_con_descuento(pct: float) -> float`
  * Valida `0 ≤ pct ≤ 100`; de lo contrario → `ValueError("pct fuera de rango")`
  * Retorna `cuota_base * (1 - pct/100)`

### 2) `ServicioComun` (usar `@dataclass`)

* **Atributos:**

  * `id: int`
  * `nombre: str` (ej.: `"Salón Social"`, `"Parqueadero Visitantes"`)
  * `tarifa: float` (costo unitario; p. ej., por hora/evento)
* **Invariantes** (en `__post_init__`):

  * `nombre.strip()` **no** puede ser vacío → `ValueError("nombre vacío")`
  * `tarifa` **> 0** → `ValueError("valor debe ser > 0")`

### 3) `AdministracionPH` (clase **normal**, sin `@dataclass`)

* **Responsabilidad:** administrar las colecciones de unidades y servicios.
* **Atributos internos:**

  * `unidades: list[UnidadPrivada]`
  * `servicios: list[ServicioComun]`
* **Constantes (`ClassVar`):**

  * `NOMBRE_MIN_LEN: int = 1`
  * `VALOR_MIN: float = 0.01`
* **Operaciones:**

  * `agregar_unidad(u: UnidadPrivada) -> None`

    * Rechaza **id duplicado** → `ValueError("id duplicado")`
  * `agregar_servicio(s: ServicioComun) -> None`

    * Rechaza **id duplicado** → `ValueError("id duplicado")`
  * `buscar_por_etiqueta(tag: str) -> list[UnidadPrivada]`

    * **Case-insensitive** (normaliza `tag` a minúsculas)
    * Devuelve una **nueva lista** con las unidades que contengan la etiqueta (no muta internos)
    * **Complejidad:** especificar y justificar (p. ej., `O(n·m)`)
  * `mapa_valores() -> dict[str, float]`

    * Devuelve un diccionario **nombre → valor** combinando primero **unidades** (`nombre` de la unidad → `cuota_base`) y luego **servicios** (`nombre` del servicio → `tarifa`)
    * **Regla de colisión por nombre:** **no sobrescribir** si la clave ya existe (prioriza la unidad frente al servicio)
    * Retorna un **dict nuevo** (modificarlo no debe afectar el estado interno)
  * `rotar_unidades(k: int) -> list[UnidadPrivada]`
    Retorna una **lista nueva** con las unidades **rotadas circularmente**.

    * `k > 0` rota hacia la **derecha**; `k < 0` rota hacia la **izquierda**.
    * Debe **normalizar** con módulo del tamaño (`k = k % n`).
    * Si `n == 0`, retorna `[]`.
    * **No** muta `self.unidades` (solo devuelve una copia rotada).
    * Donde **n** es el tamaño la lista a rotar.

  * `mover_unidad(id_unidad: int, nueva_pos: int) -> bool`
    Reordena la **lista interna** `self.unidades`, moviendo la unidad con ese id a la posición `nueva_pos`.

    * Si el id **no existe**, retorna `False` y **no** cambia el orden.
    * Si existe, **extrae** la unidad, **satura** `nueva_pos` al rango válido **después de extraer** (entre `0` y `len(self.unidades)`), inserta y retorna `True`.
    * Muta `self.unidades`.


### 4) `LiquidacionCondominio` (clase **normal**, sin `@dataclass`)

* **Responsabilidad:** acumular cargos por id y calcular total con recargo por mora.
* **Constantes (`ClassVar`):**

  * `INTERES_MORA: float = 0.05`  (5% de recargo sobre el subtotal)
  * `DESCUENTO_MAX: int = 50`      (referencial; no es obligatorio usarlo)
* **Atributos y operaciones:**

  * `__init__(residente: str)`

    * Valida `residente.strip()` **no** vacío → `ValueError("residente vacío")`
    * Crea `items: dict[int, int] = {}` (mapea `id` → `cantidad` de cargos; p. ej., meses/horas/eventos)
  * `agregar(id_item: int, cantidad: int) -> None`

    * Suma la `cantidad` al `id_item`
    * Valida `cantidad > 0` → si no, `ValueError("cantidad debe ser > 0")`
  * `total_con_recargo(admin: AdministracionPH) -> float`

    * Para cada `id` en `items`, busca su **valor unitario** priorizando **unidades** sobre **servicios**
    * **Ids desconocidos** se **ignoran**
    * `subtotal = suma(valor_unitario * cantidad)`
    * Retorna `subtotal * (1 + INTERES_MORA)`
   

---

## Mensajes de error (usar **exactamente** estos textos)

* `"nombre vacío"`
* `"valor debe ser > 0"`
* `"pct fuera de rango"`
* `"id duplicado"`
* `"residente vacío"`
* `"cantidad debe ser > 0"`

---

## Ítems del examen (mismo caso, Q1–Q5)

### Q1 — Diseño e interfaz pública 
* Implementa las **cuatro clases** con **type hints**, **docstrings** y las constantes indicadas como `ClassVar`.
* `UnidadPrivada` y `ServicioComun` deben ser `@dataclass`; `AdministracionPH` y `LiquidacionCondominio`, **no**.
* Declara las **firmas públicas mínimas** exactamente como se describen.

### Q2 — Invariantes y normalizaciones

* Valida y levanta **los mensajes exactos** en `__post_init__` (ver sección de mensajes).
* Normaliza `etiquetas` en `UnidadPrivada` (minúsculas, sin vacías/`None`, sin espacios).
* Implementa `cuota_con_descuento(pct)` con validación de rango y **sin** mutar estado.

### Q3 — Gestión de colecciones: altas y búsqueda

* Rechaza ids duplicados en altas de **unidades** y de **servicios**.
* `buscar_por_etiqueta(tag)` debe ser **case-insensitive** y devolver **lista nueva** (no mutar internas).


### Q4 — Integración: mapa de valores 

* `mapa_valores()` debe combinar primero **unidades** y luego **servicios** en un dict **nuevo**.
* En **colisión por nombre**, **no sobrescribir** (prioridad de unidad).


### Q5 — Cálculo de liquidación con recargo.

* `LiquidacionCondominio.agregar` debe acumular por id con validaciones.
* `total_con_recargo(admin)` debe:

  * Buscar por id priorizando **unidades → servicios**
  * **Ignorar ids desconocidos**
  * Aplicar `INTERES_MORA = 0.05` sobre el **subtotal**

---

## Diagrama: referencia de lo esperado

<!-- Visible en PyCharm / GitHub -->
<p align="center">
  <img src="diagrams/diagrama_clases_PH.png" alt="Diagrama de clases" width="650">
</p>

<!-- 👇 Oculto en vistas HTML, pero Pandoc lo procesa para PDF -->
<div style="display:none">
![Diagrama de clases](diagrams/diagrama_clases_PH.png){ width=60% }
</div>



---

### Entregables

1. **Este examen resuelto** (código fuente con clases).

