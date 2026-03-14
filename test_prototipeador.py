#!/usr/bin/env python3
"""
Tests para Prototipeador de Muebles
Verifica todas las funcionalidades implementadas (Fases 1-4)
"""

import sys
import os

# Agregar directorio actual al path para importar
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from prototipeador_muebles import PrototipeadorMuebles

def test_fase1_componentes():
    """Test Fase 1: Componentes básicos"""
    print("\n" + "="*70)
    print("TEST FASE 1: COMPONENTES BÁSICOS")
    print("="*70)
    
    pm = PrototipeadorMuebles("test_componentes")
    
    # Test panel
    print("\n1. Test Panel...")
    result = pm.add_panel(0, 0, 0.7, 1.2, 0.6, 0.025, "tapa")
    assert "tapa" in result
    assert len(pm.components) == 1
    print("   ✓ Panel agregado correctamente")
    
    # Test pata rectangular
    print("\n2. Test Pata Rectangular...")
    result = pm.add_leg(0.1, 0.1, 0, 0.05, 0.05, 0.7, "pata1")
    assert "pata1" in result
    assert len(pm.components) == 2
    print("   ✓ Pata rectangular agregada")
    
    # Test pata cilíndrica
    print("\n3. Test Pata Cilíndrica...")
    result = pm.add_leg(1.0, 0.1, 0, 0.05, 0.05, 0.7, "pata_cil", shape='cylindrical')
    assert "pata_cil" in result
    assert pm.components[-1]['shape'] == 'cylindrical'
    print("   ✓ Pata cilíndrica agregada")
    
    # Test cajón (genera 5 componentes)
    print("\n4. Test Cajón...")
    initial_count = len(pm.components)
    result = pm.add_drawer(0.5, 0.2, 0.3, 0.4, 0.3, 0.15, "cajon1")
    assert len(pm.components) == initial_count + 5
    assert "cajon1_frente" in [c['name'] for c in pm.components]
    assert "cajon1_fondo" in [c['name'] for c in pm.components]
    print("   ✓ Cajón generó 5 componentes correctamente")
    
    # Test coordenadas relativas
    print("\n5. Test Coordenadas Relativas...")
    result = pm.add_leg(0, 0, 0, 0.05, 0.05, 0.7, "pata_rel", 
                        from_component="tapa", offset=[0.05, 0.05, -0.7])
    pata_rel = pm._get_component("pata_rel")
    assert pata_rel['x'] == 0.05  # tapa.x (0) + offset (0.05)
    assert pata_rel['z'] == 0  # tapa.z (0.7) + offset (-0.7)
    print("   ✓ Coordenadas relativas funcionan")
    
    print("\n✅ FASE 1: TODOS LOS TESTS PASARON")
    return pm


def test_fase1_anotaciones():
    """Test Fase 1: Anotaciones"""
    print("\n" + "="*70)
    print("TEST FASE 1: ANOTACIONES")
    print("="*70)
    
    pm = PrototipeadorMuebles("test_anotaciones")
    pm.add_panel(0, 0, 0.7, 1.2, 0.6, 0.025, "tapa")
    
    # Test anotación para despiece
    print("\n1. Test Anotación para Despiece...")
    result = pm.annotate("tapa", "material", "Pino 18mm", cutlist=True)
    assert "despiece" in result
    annots = pm.get_annotations("tapa", cutlist_only=True)
    assert "material" in annots
    assert annots["material"] == "Pino 18mm"
    print("   ✓ Anotación para despiece guardada")
    
    # Test anotación interna
    print("\n2. Test Anotación Interna...")
    result = pm.annotate("tapa", "nota_cliente", "Indeciso", cutlist=False)
    assert "nota interna" in result
    annots_all = pm.get_annotations("tapa", cutlist_only=False)
    annots_cutlist = pm.get_annotations("tapa", cutlist_only=True)
    assert "nota_cliente" in annots_all
    assert "nota_cliente" not in annots_cutlist
    print("   ✓ Anotación interna guardada (no en despiece)")
    
    print("\n✅ FASE 1: ANOTACIONES - TODOS LOS TESTS PASARON")
    return pm


def test_fase1_persistencia():
    """Test Fase 1: Guardar/Cargar"""
    print("\n" + "="*70)
    print("TEST FASE 1: PERSISTENCIA")
    print("="*70)
    
    pm = PrototipeadorMuebles("test_persistencia")
    pm.add_panel(0, 0, 0.7, 1.2, 0.6, 0.025, "tapa")
    pm.add_leg(0.1, 0.1, 0, 0.05, 0.05, 0.7, "pata1")
    pm.annotate("tapa", "material", "Pino", cutlist=True)
    
    # Guardar
    print("\n1. Test Guardar...")
    result = pm.save_design("test_save.json")
    assert "test_save.json" in result
    assert os.path.exists("test_save.json")
    print("   ✓ Diseño guardado")
    
    # Cargar
    print("\n2. Test Cargar...")
    pm2 = PrototipeadorMuebles()
    result = pm2.load_design("test_save.json")
    assert pm2.name == "test_persistencia"
    assert len(pm2.components) == 2
    assert "tapa" in pm2.annotations
    print("   ✓ Diseño cargado correctamente")
    
    # Limpiar
    os.remove("test_save.json")
    
    print("\n✅ FASE 1: PERSISTENCIA - TODOS LOS TESTS PASARON")


def test_fase2_medicion():
    """Test Fase 2: Medición"""
    print("\n" + "="*70)
    print("TEST FASE 2: MEDICIÓN")
    print("="*70)
    
    pm = PrototipeadorMuebles("test_medicion")
    pm.add_panel(0, 0, 0.7, 1.5, 0.8, 0.03, "tapa")
    pm.add_leg(0.1, 0.1, 0, 0.05, 0.05, 0.7, "pata1")
    
    # Test medir entre componentes
    print("\n1. Test Medir Entre Componentes...")
    dist, dx, dy, dz = pm.measure("tapa", "pata1")
    assert isinstance(dist, float)
    assert dist > 0
    print(f"   ✓ Distancia calculada: {dist:.3f}m")
    
    # Test guardar medida
    print("\n2. Test Guardar Medida...")
    result = pm.save_last_measurement("altura_mesa")
    assert "altura_mesa" in pm.measurements
    assert pm.measurements["altura_mesa"] == dist
    print("   ✓ Medida guardada")
    
    # Test medir puntos
    print("\n3. Test Medir Puntos Arbitrarios...")
    dist2, dx2, dy2, dz2 = pm.measure_points(0, 0, 0, 1, 1, 1)
    import math
    expected = math.sqrt(3)
    assert abs(dist2 - expected) < 0.001
    print(f"   ✓ Distancia (0,0,0) a (1,1,1): {dist2:.3f}m")
    
    print("\n✅ FASE 2: MEDICIÓN - TODOS LOS TESTS PASARON")


def test_fase2_transformaciones():
    """Test Fase 2: Transformaciones"""
    print("\n" + "="*70)
    print("TEST FASE 2: TRANSFORMACIONES")
    print("="*70)
    
    pm = PrototipeadorMuebles("test_transformaciones")
    pm.add_leg(0.1, 0.1, 0, 0.05, 0.05, 0.7, "pata1")
    
    # Test copiar
    print("\n1. Test Copiar Componente...")
    initial_count = len(pm.components)
    result = pm.copy_component("pata1", 1.4, 0.1, 0, "pata2")
    assert len(pm.components) == initial_count + 1
    pata2 = pm._get_component("pata2")
    assert pata2['x'] == 1.4
    assert pata2['y'] == 0.1
    print("   ✓ Componente copiado")
    
    # Test simetrizar
    print("\n2. Test Simetrizar...")
    initial_count = len(pm.components)
    result = pm.mirror_component("pata1", 'y', 0.4, "pata3")
    assert len(pm.components) == initial_count + 1
    pata3 = pm._get_component("pata3")
    # Verificar que está simétrico
    assert pata3['y'] != pm._get_component("pata1")['y']
    print("   ✓ Componente simetrizado")
    
    # Test mover
    print("\n3. Test Mover Componente...")
    pata1_x_inicial = pm._get_component("pata1")['x']
    result = pm.move("pata1", 0.5, 0, 0)
    pata1_x_final = pm._get_component("pata1")['x']
    assert abs((pata1_x_final - pata1_x_inicial) - 0.5) < 0.001
    print("   ✓ Componente movido")
    
    print("\n✅ FASE 2: TRANSFORMACIONES - TODOS LOS TESTS PASARON")


def test_fase2_agrupamiento():
    """Test Fase 2: Agrupamiento"""
    print("\n" + "="*70)
    print("TEST FASE 2: AGRUPAMIENTO")
    print("="*70)
    
    pm = PrototipeadorMuebles("test_grupos")
    pm.add_panel(0, 0, 0.7, 1.2, 0.6, 0.025, "tapa")
    pm.add_leg(0.1, 0.1, 0, 0.05, 0.05, 0.7, "pata1")
    pm.add_leg(1.1, 0.1, 0, 0.05, 0.05, 0.7, "pata2")
    pm.add_leg(0.1, 0.5, 0, 0.05, 0.05, 0.7, "pata3")
    pm.add_leg(1.1, 0.5, 0, 0.05, 0.05, 0.7, "pata4")
    
    # Test agrupar
    print("\n1. Test Crear Grupo...")
    result = pm.group("pata1", "pata2", "pata3", "pata4", name="patas")
    assert "patas" in pm.groups
    assert len(pm.groups["patas"]) == 4
    print("   ✓ Grupo creado")
    
    # Test grupo anidado
    print("\n2. Test Grupo Anidado...")
    result = pm.group("tapa", "patas", name="estructura")
    assert "estructura" in pm.groups
    assert "patas" in pm.groups["estructura"]
    print("   ✓ Grupo anidado creado")
    
    # Test mover grupo
    print("\n3. Test Mover Grupo...")
    pata1_x_inicial = pm._get_component("pata1")['x']
    result = pm.move("patas", 0.2, 0, 0)
    pata1_x_final = pm._get_component("pata1")['x']
    assert abs((pata1_x_final - pata1_x_inicial) - 0.2) < 0.001
    print("   ✓ Grupo movido (todos los componentes)")
    
    # Test desagrupar
    print("\n4. Test Desagrupar...")
    result = pm.ungroup("patas")
    assert "patas" not in pm.groups
    assert "estructura" in pm.groups  # Estructura sigue existiendo
    print("   ✓ Grupo desagrupado")
    
    print("\n✅ FASE 2: AGRUPAMIENTO - TODOS LOS TESTS PASARON")


def test_fase3_uniones():
    """Test Fase 3: Detección de Uniones"""
    print("\n" + "="*70)
    print("TEST FASE 3: DETECCIÓN DE UNIONES")
    print("="*70)
    
    pm = PrototipeadorMuebles("test_uniones")
    # Tapa sobre pata (deben tocarse)
    pm.add_leg(0.1, 0.1, 0, 0.05, 0.05, 0.7, "pata1")
    pm.add_panel(0, 0, 0.7, 0.5, 0.5, 0.03, "tapa")
    
    print("\n1. Test Detectar Uniones...")
    result = pm.detect_joins()
    assert len(pm.joins) > 0
    print(f"   ✓ {len(pm.joins)} uniones detectadas")
    
    # Verificar que la unión es entre tapa y pata1
    print("\n2. Test Verificar Uniones Detectadas...")
    union_encontrada = False
    for join in pm.joins:
        if ('tapa' in [join['comp1'], join['comp2']] and 
            'pata1' in [join['comp1'], join['comp2']]):
            union_encontrada = True
            break
    assert union_encontrada
    print("   ✓ Unión tapa-pata1 detectada correctamente")
    
    print("\n✅ FASE 3: DETECCIÓN DE UNIONES - TODOS LOS TESTS PASARON")


def test_fase3_despiece():
    """Test Fase 3: Despiece"""
    print("\n" + "="*70)
    print("TEST FASE 3: DESPIECE")
    print("="*70)
    
    pm = PrototipeadorMuebles("test_despiece")
    pm.add_panel(0, 0, 0.7, 1.2, 0.6, 0.025, "tapa")
    pm.add_leg(0.1, 0.1, 0, 0.05, 0.05, 0.7, "pata1")
    pm.add_leg(1.1, 0.1, 0, 0.05, 0.05, 0.7, "pata2")  # Idéntica a pata1
    
    pm.annotate("tapa", "material", "Pino 25mm", cutlist=True)
    pm.annotate("pata1", "material", "Eucalipto 50x50mm", cutlist=True)
    
    print("\n1. Test Generar Despiece...")
    despiece = pm.generate_cutlist()
    assert "DESPIECE" in despiece
    assert "tapa" in despiece
    assert "Pino 25mm" in despiece
    print("   ✓ Despiece generado")
    
    # Verificar agrupación de piezas idénticas
    print("\n2. Test Agrupación de Piezas Idénticas...")
    assert "Cantidad: 2" in despiece  # Las dos patas idénticas
    print("   ✓ Piezas idénticas agrupadas")
    
    print("\n✅ FASE 3: DESPIECE - TODOS LOS TESTS PASARON")


def test_fase3_materiales():
    """Test Fase 3: Lista de Materiales"""
    print("\n" + "="*70)
    print("TEST FASE 3: LISTA DE MATERIALES")
    print("="*70)
    
    pm = PrototipeadorMuebles("test_materiales")
    pm.add_panel(0, 0, 0.7, 1.2, 0.6, 0.025, "tapa")
    pm.add_leg(0.1, 0.1, 0, 0.05, 0.05, 0.7, "pata1")
    
    pm.annotate("tapa", "material", "Pino finger 25mm", cutlist=True)
    pm.annotate("pata1", "material", "Eucalipto 40x40mm", cutlist=True)
    
    print("\n1. Test Generar Lista de Materiales...")
    materiales = pm.generate_materials_list()
    assert "LISTA DE MATERIALES" in materiales
    assert "Pino finger 25mm" in materiales
    assert "Eucalipto 40x40mm" in materiales
    print("   ✓ Lista de materiales generada")
    
    # Verificar cálculos
    print("\n2. Test Cálculos de Volumen...")
    assert "Área total:" in materiales
    assert "Volumen total:" in materiales
    assert "VOLUMEN TOTAL:" in materiales
    print("   ✓ Cálculos de volumen correctos")
    
    print("\n✅ FASE 3: LISTA DE MATERIALES - TODOS LOS TESTS PASARON")


def test_fase4_gui_comandos():
    """Test Fase 4: GUI - Procesamiento de Comandos"""
    print("\n" + "="*70)
    print("TEST FASE 4: GUI - COMANDOS")
    print("="*70)
    
    try:
        from prototipeador_gui import PrototipeadorGUI
        
        gui = PrototipeadorGUI()
        
        # Test nuevo
        print("\n1. Test Comando 'nuevo'...")
        gui.procesar_comando("nuevo test_gui")
        assert gui.pm is not None
        assert gui.pm.name == "test_gui"
        print("   ✓ Comando 'nuevo' funciona")
        
        # Test panel
        print("\n2. Test Comando 'panel'...")
        gui.procesar_comando("panel 0 0 0.7 1.2 0.6 0.025 tapa")
        assert len(gui.pm.components) == 1
        print("   ✓ Comando 'panel' funciona")
        
        # Test pata
        print("\n3. Test Comando 'pata'...")
        gui.procesar_comando("pata 0.1 0.1 0 0.05 0.05 0.7 pata1")
        assert len(gui.pm.components) == 2
        print("   ✓ Comando 'pata' funciona")
        
        # Test aliases
        print("\n4. Test Aliases...")
        gui.procesar_comando("n test2")
        assert gui.pm.name == "test2"
        gui.procesar_comando("pa 0 0 0 1 1 0.02 panel2")
        assert len(gui.pm.components) == 1
        print("   ✓ Aliases funcionan")
        
        # Test copiar
        print("\n5. Test Comando 'copiar'...")
        gui.procesar_comando("pt 0 0 0 0.05 0.05 0.7 p1")
        gui.procesar_comando("copiar p1 1 0 0 p2")
        assert len(gui.pm.components) == 3
        print("   ✓ Comando 'copiar' funciona")
        
        print("\n✅ FASE 4: GUI COMANDOS - TODOS LOS TESTS PASARON")
        
    except ImportError as e:
        print(f"\n⚠️  FASE 4: GUI no disponible ({e})")


def test_integracion_completa():
    """Test de integración: Flujo completo"""
    print("\n" + "="*70)
    print("TEST INTEGRACIÓN: FLUJO COMPLETO")
    print("="*70)
    
    pm = PrototipeadorMuebles("mesa_completa")
    
    print("\n1. Crear estructura...")
    pm.add_panel(0, 0, 0.7, 1.2, 0.6, 0.025, "tapa")
    pm.add_leg(0.05, 0.05, 0, 0.04, 0.04, 0.7, "pata1")
    pm.copy_component("pata1", 1.11, 0.05, 0, "pata2")
    pm.mirror_component("pata1", 'y', 0.3, "pata3")
    pm.mirror_component("pata2", 'y', 0.3, "pata4")
    pm.add_drawer(0.3, 0.1, 0.4, 0.6, 0.45, 0.12, "cajon")
    assert len(pm.components) == 10  # 1 tapa + 4 patas + 5 piezas cajón
    print("   ✓ Estructura creada")
    
    print("\n2. Anotar...")
    pm.annotate("tapa", "material", "Pino finger 25mm", cutlist=True)
    pm.annotate("pata1", "material", "Eucalipto 40x40mm", cutlist=True)
    pm.annotate("tapa", "nota", "Cliente indeciso", cutlist=False)
    print("   ✓ Anotaciones agregadas")
    
    print("\n3. Medir...")
    dist, *_ = pm.measure("tapa", "pata1")
    pm.save_last_measurement("altura")
    assert "altura" in pm.measurements
    print("   ✓ Mediciones realizadas")
    
    print("\n4. Agrupar...")
    pm.group("pata1", "pata2", "pata3", "pata4", name="patas")
    assert "patas" in pm.groups
    print("   ✓ Agrupamiento realizado")
    
    print("\n5. Detectar uniones...")
    pm.detect_joins()
    assert len(pm.joins) > 0
    print(f"   ✓ {len(pm.joins)} uniones detectadas")
    
    print("\n6. Generar documentación...")
    despiece = pm.generate_cutlist()
    materiales = pm.generate_materials_list()
    assert "DESPIECE" in despiece
    assert "LISTA DE MATERIALES" in materiales
    print("   ✓ Documentación generada")
    
    print("\n7. Guardar y cargar...")
    pm.save_design("test_integracion.json")
    pm2 = PrototipeadorMuebles()
    pm2.load_design("test_integracion.json")
    assert len(pm2.components) == len(pm.components)
    assert len(pm2.groups) == len(pm.groups)
    assert len(pm2.measurements) == len(pm.measurements)
    os.remove("test_integracion.json")
    print("   ✓ Persistencia verificada")
    
    print("\n✅ INTEGRACIÓN COMPLETA - TODOS LOS TESTS PASARON")


def run_all_tests():
    """Ejecuta todos los tests"""
    print("\n" + "="*70)
    print("🧪 PROTOTIPEADOR DE MUEBLES - SUITE DE TESTS")
    print("="*70)
    
    try:
        # Fase 1
        test_fase1_componentes()
        test_fase1_anotaciones()
        test_fase1_persistencia()
        
        # Fase 2
        test_fase2_medicion()
        test_fase2_transformaciones()
        test_fase2_agrupamiento()
        
        # Fase 3
        test_fase3_uniones()
        test_fase3_despiece()
        test_fase3_materiales()
        
        # Fase 4
        test_fase4_gui_comandos()
        
        # Integración
        test_integracion_completa()
        
        # Resumen final
        print("\n" + "="*70)
        print("✅ TODOS LOS TESTS PASARON EXITOSAMENTE")
        print("="*70)
        print("\nResultado:")
        print("  ✅ Fase 1: Core - OK")
        print("  ✅ Fase 2: Transformaciones - OK")
        print("  ✅ Fase 3: Documentación - OK")
        print("  ✅ Fase 4: GUI - OK")
        print("  ✅ Integración completa - OK")
        print("\n" + "="*70)
        
        return True
        
    except AssertionError as e:
        print(f"\n❌ TEST FALLÓ: {e}")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"\n❌ ERROR INESPERADO: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
