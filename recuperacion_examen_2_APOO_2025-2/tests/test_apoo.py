
# Compatible con Python 3.12+
# - Usa unittest estándar (sin dependencias externas)
# - No compara cadenas de firmas (evita variaciones entre versiones)
# - Mensajes en assertAlmostEqual pasan vía msg=... (válido 3.8+)

import unittest
import inspect
import dataclasses

# =========================
# Import robusto de solución
# =========================
model_module = None
try:
    # solución esperada en src/model.py
    from src import model as model_module
except Exception:
    try:
        # fallback si está en la raíz
        import model as model_module
    except Exception:
        model_module = None

# Flags de disponibilidad de clases
unidad_defined = hasattr(model_module, "UnidadPrivada") if model_module else False
servicio_defined = hasattr(model_module, "ServicioComun") if model_module else False
admin_defined = hasattr(model_module, "AdministracionPH") if model_module else False
liqui_defined = hasattr(model_module, "LiquidacionCondominio") if model_module else False

# Referencias seguras
if unidad_defined:
    UnidadPrivada = getattr(model_module, "UnidadPrivada")
if servicio_defined:
    ServicioComun = getattr(model_module, "ServicioComun")
if admin_defined:
    AdministracionPH = getattr(model_module, "AdministracionPH")
if liqui_defined:
    LiquidacionCondominio = getattr(model_module, "LiquidacionCondominio")


# =========================
# Q1 — Diseño e interfaz pública
# =========================
class TestQ1Disenio(unittest.TestCase):

    @unittest.skipUnless(unidad_defined and servicio_defined, "UnidadPrivada/ServicioComun no definidos")
    def test_dataclasses(self):
        self.assertTrue(hasattr(UnidadPrivada, "__dataclass_fields__"),
                        "UnidadPrivada debe ser @dataclass")
        self.assertTrue(hasattr(ServicioComun, "__dataclass_fields__"),
                        "ServicioComun debe ser @dataclass")

    @unittest.skipUnless(admin_defined and liqui_defined, "AdministracionPH/LiquidacionCondominio no definidos")
    def test_no_dataclass_para_admin_y_liqui(self):
        self.assertFalse(dataclasses.is_dataclass(AdministracionPH),
                         "AdministracionPH NO debe ser dataclass")
        self.assertFalse(dataclasses.is_dataclass(LiquidacionCondominio),
                         "LiquidacionCondominio NO debe ser dataclass")

    @unittest.skipUnless(unidad_defined and servicio_defined and admin_defined and liqui_defined,
                         "Faltan clases para validar firmas y constantes")
    def test_firmas_y_classvar(self):
        # Firma de cuota_con_descuento(pct)
        self.assertTrue(callable(getattr(UnidadPrivada, "cuota_con_descuento", None)),
                        "Falta UnidadPrivada.cuota_con_descuento(pct: float) -> float")
        sig = inspect.signature(UnidadPrivada.cuota_con_descuento)
        params = list(sig.parameters.values())
        self.assertEqual(len(params), 2, "cuota_con_descuento debe tener 1 parámetro además de self (pct)")
        self.assertEqual(params[1].name, "pct", "El parámetro debe llamarse 'pct'")

        # Constantes ClassVar (solo existencia, sin validar tipos para evitar fragilidad)
        for cls, names in [
            (AdministracionPH, ["NOMBRE_MIN_LEN", "VALOR_MIN"]),
            (LiquidacionCondominio, ["INTERES_MORA", "DESCUENTO_MAX"]),
        ]:
            for name in names:
                self.assertTrue(hasattr(cls, name), f"Falta constante {cls.__name__}.{name}")


# =========================
# Q2 — Invariantes y normalizaciones
# =========================
class TestQ2Invariantes(unittest.TestCase):

    @unittest.skipUnless(unidad_defined and servicio_defined, "UnidadPrivada/ServicioComun no definidos")
    def test_validaciones_basicas(self):
        with self.assertRaisesRegex(ValueError, r"^nombre vacío$"):
            UnidadPrivada(1, "   ", 150000.0, [])
        with self.assertRaisesRegex(ValueError, r"^valor debe ser > 0$"):
            UnidadPrivada(2, "Apto 101", 0.0, [])

        with self.assertRaisesRegex(ValueError, r"^nombre vacío$"):
            ServicioComun(1, "   ", 5000.0)
        with self.assertRaisesRegex(ValueError, r"^valor debe ser > 0$"):
            ServicioComun(2, "Salón Social", 0.0)

    @unittest.skipUnless(unidad_defined, "UnidadPrivada no definida")
    def test_normalizacion_etiquetas(self):
        u = UnidadPrivada(10, "Apto 301 - Torre A", 200000.0, [" Torre-A ", "Parqueadero", "", None])
        self.assertEqual(u.etiquetas, ["torre-a", "parqueadero"],
                         "Las etiquetas deben normalizarse a minúsculas y sin vacías/None")

    @unittest.skipUnless(unidad_defined, "UnidadPrivada no definida")
    def test_descuento_rango_y_no_mutacion(self):
        u = UnidadPrivada(11, "Apto 302", 200000.0, [])
        self.assertAlmostEqual(u.cuota_con_descuento(10), 180000.0, places=4,
                               msg="Descuento 10% sobre 200000 debe dar 180000")
        with self.assertRaisesRegex(ValueError, r"^pct fuera de rango$"):
            u.cuota_con_descuento(150)
        self.assertEqual(u.cuota_base, 200000.0, "El método no debe mutar cuota_base")


# =========================
# Q3 — Altas y búsqueda por etiqueta
# =========================
class TestQ3Colecciones(unittest.TestCase):

    def setUp(self):
        if admin_defined and unidad_defined and servicio_defined:
            self.admin = AdministracionPH()
            self.admin.agregar_unidad(UnidadPrivada(1, "Apto 101", 100000.0, ["torre-a", "parqueadero"]))
            self.admin.agregar_unidad(UnidadPrivada(2, "Apto 102", 120000.0, ["torre-a"]))
            self.admin.agregar_servicio(ServicioComun(10, "Parqueadero Visitantes", 8000.0))

    @unittest.skipUnless(admin_defined and unidad_defined and servicio_defined, "Faltan clases")
    def test_altas_con_id_duplicado(self):
        with self.assertRaisesRegex(ValueError, r"^id duplicado$"):
            self.admin.agregar_unidad(UnidadPrivada(1, "Apto 999", 90000.0, []))
        with self.assertRaisesRegex(ValueError, r"^id duplicado$"):
            self.admin.agregar_servicio(ServicioComun(10, "Otro", 7000.0))

    @unittest.skipUnless(admin_defined and unidad_defined, "Faltan clases")
    def test_buscar_por_etiqueta_case_insensitive_y_no_mutacion(self):
        res = self.admin.buscar_por_etiqueta("PARQUEADERO")
        self.assertEqual(len(res), 1, "Debe encontrar 1 unidad con etiqueta 'parqueadero'")
        self.assertEqual(res[0].nombre, "Apto 101")
        # No mutar internos
        res.clear()
        self.assertEqual(len(self.admin.unidades), 2,
                         "Modificar la lista devuelta no debe afectar las colecciones internas")

# =========================
# Q3b — Operaciones sencillas sobre listas (rotar y mover)
# =========================
@unittest.skipUnless(admin_defined and unidad_defined, "Faltan clases")
class TestQ3bListOps(unittest.TestCase):

    def setUp(self):
        self.admin = AdministracionPH()
        self.admin.agregar_unidad(UnidadPrivada(1, "Apto 101", 100000.0, ["torre-a"]))
        self.admin.agregar_unidad(UnidadPrivada(2, "Apto 102", 120000.0, ["torre-a"]))
        self.admin.agregar_unidad(UnidadPrivada(3, "Apto 201", 150000.0, ["torre-b"]))

    def _nombres(self, lst):
        return [u.nombre for u in lst]

    def test_rotar_unidades_no_muta_internos(self):
        original = self._nombres(self.admin.unidades)
        out = self.admin.rotar_unidades(1)   # derecha 1: ["Apto 201", "Apto 101", "Apto 102"]
        self.assertEqual(self._nombres(out), ["Apto 201", "Apto 101", "Apto 102"],
                         "Rotación a la derecha en 1 no coincide")
        self.assertEqual(self._nombres(self.admin.unidades), original,
                         "rotar_unidades NO debe mutar la lista interna")

    def test_rotar_unidades_k_negativo_y_grande(self):
        # n = 3; k = -5 equivale a rotar +1 (porque -5 % 3 == 1)
        out = self.admin.rotar_unidades(-5)
        self.assertEqual(self._nombres(out), ["Apto 201", "Apto 101", "Apto 102"])

    def test_rotar_unidades_lista_vacia(self):
        admin2 = AdministracionPH()
        self.assertEqual(admin2.rotar_unidades(3), [], "En lista vacía debe devolver []")

    def test_mover_unidad_existente(self):
        ok = self.admin.mover_unidad(3, 0)  # mover "Apto 201" al inicio
        self.assertTrue(ok, "Debe retornar True si encuentra y mueve")
        self.assertEqual(self._nombres(self.admin.unidades), ["Apto 201", "Apto 101", "Apto 102"])

    def test_mover_unidad_no_existente(self):
        original = self._nombres(self.admin.unidades)
        ok = self.admin.mover_unidad(999, 1)
        self.assertFalse(ok, "Debe retornar False si el id no existe")
        self.assertEqual(self._nombres(self.admin.unidades), original,
                         "Si no existe el id, no debe cambiar el orden")

    def test_mover_unidad_satura_rangos(self):
        # Saturación por arriba: colocar al final
        ok = self.admin.mover_unidad(1, 999)
        self.assertTrue(ok)
        self.assertEqual(self._nombres(self.admin.unidades), ["Apto 102", "Apto 201", "Apto 101"])
        # Preparar un nuevo admin para saturación por abajo
        admin2 = AdministracionPH()
        admin2.agregar_unidad(UnidadPrivada(1, "Apto 101", 100000.0, []))
        admin2.agregar_unidad(UnidadPrivada(2, "Apto 102", 120000.0, []))
        admin2.agregar_unidad(UnidadPrivada(3, "Apto 201", 150000.0, []))
        ok2 = admin2.mover_unidad(3, -10)
        self.assertTrue(ok2)
        self.assertEqual([u.nombre for u in admin2.unidades], ["Apto 201", "Apto 101", "Apto 102"],
                         "nueva_pos negativa debe saturarse a 0")


# =========================
# Q4 — Mapa de valores combinado
# =========================
class TestQ4MapaValores(unittest.TestCase):

    @unittest.skipUnless(admin_defined and unidad_defined and servicio_defined, "Faltan clases")
    def test_prioriza_unidad_en_colision_por_nombre(self):
        admin = AdministracionPH()
        admin.agregar_unidad(UnidadPrivada(1, "Parqueadero Visitantes", 100000.0, []))
        admin.agregar_servicio(ServicioComun(99, "Parqueadero Visitantes", 5000.0))
        admin.agregar_servicio(ServicioComun(5, "Salón Social", 200000.0))
        mp = admin.mapa_valores()
        self.assertEqual(mp["Parqueadero Visitantes"], 100000.0,
                         "En colisión por nombre, debe conservar el valor de la UNIDAD")
        self.assertEqual(mp["Salón Social"], 200000.0)
        # dict nuevo (no afecta internos)
        mp["Parqueadero Visitantes"] = 1.0
        mp2 = admin.mapa_valores()
        self.assertEqual(mp2["Parqueadero Visitantes"], 100000.0,
                         "Modificar el dict retornado no debe cambiar el estado interno")


# =========================
# Q5 — Liquidación con recargo
# =========================
class TestQ5Liquidacion(unittest.TestCase):

    def setUp(self):
        if admin_defined and unidad_defined and servicio_defined and liqui_defined:
            self.admin = AdministracionPH()
            # id=1 presente en unidad y servicio para probar prioridad por id
            self.admin.agregar_unidad(UnidadPrivada(1, "Apto 101", 100000.0, []))
            self.admin.agregar_servicio(ServicioComun(1, "Servicio Mismo Id", 200000.0))
            # servicio id=30 usado en CA de totales
            self.admin.agregar_servicio(ServicioComun(30, "Parqueadero Evento", 80000.0))

    @unittest.skipUnless(liqui_defined, "LiquidacionCondominio no definida")
    def test_validaciones_constructor_y_agregar(self):
        with self.assertRaisesRegex(ValueError, r"^residente vacío$"):
            LiquidacionCondominio("   ")
        liq = LiquidacionCondominio("Ana")
        with self.assertRaisesRegex(ValueError, r"^cantidad debe ser > 0$"):
            liq.agregar(1, 0)

    @unittest.skipUnless(liqui_defined and admin_defined and servicio_defined, "Faltan clases")
    def test_total_con_recargo_ids_desconocidos(self):
        liq = LiquidacionCondominio("Luis")
        liq.agregar(999, 1)     # desconocido -> ignorado
        liq.agregar(30, 2)      # 2 * 80000
        total = liq.total_con_recargo(self.admin)
        self.assertAlmostEqual(total, 168000.0, places=4,
                               msg="(2*80000) * 1.05 = 168000.0")

    @unittest.skipUnless(liqui_defined and admin_defined and unidad_defined and servicio_defined, "Faltan clases")
    def test_prioridad_unidad_sobre_servicio_por_id(self):
        liq = LiquidacionCondominio("Eva")
        liq.agregar(1, 1)  # id=1 existe en unidad y servicio; debe usar valor de la UNIDAD (100000)
        total = liq.total_con_recargo(self.admin)
        self.assertAlmostEqual(total, 105000.0, places=4,
                               msg="Prioriza UNIDAD: 100000 * 1.05 = 105000.0")


# =========================
# Q6 — Casos de aceptación
# =========================
class TestQ6Aceptacion(unittest.TestCase):

    def setUp(self):
        if admin_defined and unidad_defined and servicio_defined:
            self.admin = AdministracionPH()
            self.admin.agregar_unidad(UnidadPrivada(1, "Apto 201", 150000.0, [" Torre-A ", "Parqueadero", "", None]))
            self.admin.agregar_unidad(UnidadPrivada(2, "Apto 202", 180000.0, ["torre-b"]))
            self.admin.agregar_servicio(ServicioComun(30, "Parqueadero Evento", 80000.0))

    @unittest.skipUnless(unidad_defined, "UnidadPrivada no definida")
    def test_CA1_normalizacion_etiquetas(self):
        u = UnidadPrivada(9, "Apto 303", 210000.0, ["  Torre-B  ", "  mascotas ", "", None])
        self.assertEqual(u.etiquetas, ["torre-b", "mascotas"])

    @unittest.skipUnless(unidad_defined and servicio_defined, "Faltan clases")
    def test_CA2_validaciones_post_init(self):
        with self.assertRaisesRegex(ValueError, r"^nombre vacío$"):
            UnidadPrivada(7, "   ", 150000.0, [])
        with self.assertRaisesRegex(ValueError, r"^valor debe ser > 0$"):
            ServicioComun(77, "Parqueadero", 0.0)

    @unittest.skipUnless(unidad_defined, "UnidadPrivada no definida")
    def test_CA3_descuento_valido_e_invalido(self):
        u = UnidadPrivada(8, "Apto 101", 200000.0, [])
        self.assertAlmostEqual(u.cuota_con_descuento(10), 180000.0, places=4)
        with self.assertRaisesRegex(ValueError, r"^pct fuera de rango$"):
            u.cuota_con_descuento(150)

    @unittest.skipUnless(admin_defined and unidad_defined, "Faltan clases")
    def test_CA4_alta_duplicada(self):
        with self.assertRaisesRegex(ValueError, r"^id duplicado$"):
            self.admin.agregar_unidad(UnidadPrivada(1, "Apto X", 123.0, []))

    @unittest.skipUnless(admin_defined and unidad_defined, "Faltan clases")
    def test_CA5_busqueda_por_etiqueta(self):
        res = self.admin.buscar_por_etiqueta("PARQUEADERO")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0].nombre, "Apto 201")

    @unittest.skipUnless(admin_defined and unidad_defined and servicio_defined, "Faltan clases")
    def test_CA6_mapa_colision_por_nombre_prioriza_unidad(self):
        self.admin.agregar_unidad(UnidadPrivada(3, "Parqueadero Visitantes", 100000.0, []))
        self.admin.agregar_servicio(ServicioComun(4, "Parqueadero Visitantes", 5000.0))
        mp = self.admin.mapa_valores()
        self.assertEqual(mp["Parqueadero Visitantes"], 100000.0)

    @unittest.skipUnless(liqui_defined and admin_defined, "Faltan clases")
    def test_CA7_validaciones_liquidacion(self):
        with self.assertRaisesRegex(ValueError, r"^residente vacío$"):
            LiquidacionCondominio("   ")
        liq = LiquidacionCondominio("Mario")
        with self.assertRaisesRegex(ValueError, r"^cantidad debe ser > 0$"):
            liq.agregar(1, 0)

    @unittest.skipUnless(liqui_defined and admin_defined and servicio_defined, "Faltan clases")
    def test_CA8_total_con_recargo_ignora_ids_desconocidos(self):
        liq = LiquidacionCondominio("Luisa")
        liq.agregar(999, 1)  # desconocido
        liq.agregar(30, 2)   # 2*80000
        total = liq.total_con_recargo(self.admin)
        self.assertAlmostEqual(total, 168000.0, places=4,
                               msg="Solo debe contar el servicio existente: (2*80000)*1.05 = 168000.0")

if __name__ == "__main__":
    # Verbosity=2 para que PyCharm/CLI muestren nombres de pruebas y mensajes claros
    unittest.main(verbosity=2)
