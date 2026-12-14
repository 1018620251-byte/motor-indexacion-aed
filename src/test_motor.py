import os
from motor import MotorIndexacion

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_1K = os.path.join(BASE_DIR, "..", "datos", "personas_1k.csv")

def ejecutar_pruebas():
    print("=== INICIANDO PRUEBAS DE FUNCIONAMIENTO Y CONSISTENCIA ===")
    motor = MotorIndexacion()
    
    # 1. Prueba de carga (RF01)
    total = motor.cargar_csv(RUTA_1K)
    assert total == 1000, f"Se esperaban 1000 registros, se cargaron {total}"
    stats = motor.obtener_estadisticas()
    assert stats["total_registros"] == stats["elementos_avl"] == stats["elementos_trie"] == stats["elementos_heap"] == 1000
    print("[OK] Prueba 1: Carga e indexación consistente en las 4 estructuras (1000 registros).")

    # 2. Prueba de inserción y prevención de duplicados (RF07)
    motor.insertar_registro(999999, "Yomar", "Osis Ortiz", 22, "Andahuaylas", 1000)
    assert len(motor) == 1001
    assert motor.buscar_por_codigo(999999).nombres == "Yomar"
    try:
        motor.insertar_registro(999999, "Duplicado", "Test", 20, "Lima", 500)
        assert False, "Debió lanzar ValueError por código duplicado"
    except ValueError:
        pass
    print("[OK] Prueba 2: Inserción sincronizada y bloqueo de códigos duplicados.")

    # 3. Prueba de actualización sincronizada (RF08)
    motor.actualizar_registro(999999, apellidos="Zúñiga Prado", puntaje=999)
    assert len(motor.buscar_por_prefijo("Zúñiga")) >= 1
    assert motor.buscar_por_codigo(999999).puntaje == 999
    print("[OK] Prueba 3: Actualización reflejada en Hash, Trie y Heap Adaptable.")

    # 4. Prueba de eliminación sincronizada (RF09)
    eliminado = motor.eliminar_registro(999999)
    assert eliminado is True
    assert motor.buscar_por_codigo(999999) is None
    stats_final = motor.obtener_estadisticas()
    assert stats_final["total_registros"] == stats_final["elementos_avl"] == stats_final["elementos_trie"] == stats_final["elementos_heap"] == 1000
    print("[OK] Prueba 4: Eliminación retirada correctamente de las 4 estructuras.")
    print("\n¡TODAS LAS PRUEBAS PASARON EXITOSAMENTE!")

if __name__ == "__main__":
    ejecutar_pruebas()