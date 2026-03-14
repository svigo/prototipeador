# 🪑 Prototipeador de Muebles v1.0

Sistema de diseño de muebles con despiece y documentación técnica para trabajo rápido con clientes.

---

## ✨ Características

- ✅ **Componentes básicos**: Panel, pata, cajón
- ✅ **Anotaciones libres** (con flag para despiece)
- ✅ **Coordenadas relativas** (desde piso o desde otros componentes)
- ✅ **Medición avanzada** (entre componentes o puntos arbitrarios)
- ✅ **Guardar medidas** con nombre
- ✅ **Transformaciones**: Copiar, simetrizar
- ✅ **Agrupamiento** manual + anidado
- ✅ **Despiece automático** (agrupa piezas idénticas)
- ✅ **Lista de materiales** (con cálculos de área/volumen)
- ✅ **Detección de uniones** automática

---

## 🚀 Uso Rápido

```python
from prototipeador_muebles import PrototipeadorMuebles

# Crear mueble
pm = PrototipeadorMuebles("mesa_escritorio")

# Agregar componentes
pm.add_panel(0, 0, 0.7, 1.2, 0.6, 0.025, "tapa")
pm.add_leg(0.05, 0.05, 0, 0.04, 0.04, 0.7, "pata1")

# Copiar y simetrizar
pm.copy_component("pata1", 1.11, 0.05, 0, "pata2")
pm.mirror_component("pata1", 'y', 0.3, "pata3")
pm.mirror_component("pata2", 'y', 0.3, "pata4")

# Cajón
pm.add_drawer(0.3, 0.1, 0.4, 0.6, 0.45, 0.12, "cajon")

# Anotar materiales (para despiece)
pm.annotate("tapa", "material", "Pino finger 25mm", cutlist=True)
pm.annotate("tapa", "acabado", "Aceite natural", cutlist=True)
pm.annotate("pata1", "material", "Eucalipto 40×40mm", cutlist=True)

# Generar documentación
pm.detect_joins()
print(pm.generate_cutlist())
print(pm.generate_materials_list())

# Guardar
pm.save_design("mesa_escritorio.json")
```

---

## 📦 Instalación

```bash
git clone https://github.com/TU-USUARIO/prototipeador-muebles.git
cd prototipeador-muebles
pip install -r requirements.txt
```

### Requisitos

- Python 3.8+
- matplotlib
- numpy

---

## 📋 Workflow con Cliente

### 1. Bosquejo Rápido
```python
pm = PrototipeadorMuebles("mesa_juan")

# Agregar mientras conversas
pm.add_panel(0, 0, 0.7, 1.5, 0.8, 0.025, "tapa")
pm.add_leg(0.1, 0.1, 0, 0.05, 0.05, 0.7, "pata1")

# Cliente: "Quiero 4 patas"
pm.copy_component("pata1", 1.4, 0.1, 0, "pata2")
pm.mirror_component("pata1", 'y', 0.4, "pata3")
pm.mirror_component("pata2", 'y', 0.4, "pata4")
```

### 2. Especificar Materiales
```python
pm.annotate("tapa", "material", "Pino finger 25mm", cutlist=True)
pm.annotate("tapa", "acabado", "Lacar blanco", cutlist=True)

# Notas internas (no aparecen en despiece)
pm.annotate("tapa", "nota_cliente", "Indeciso con color")
```

### 3. Verificar Medidas
```python
dist, *_ = pm.measure("tapa", "pata1")
print(f"Altura: {dist*100:.0f}cm")
pm.save_last_measurement("altura_mesa")
```

### 4. Generar Documentación
```python
pm.detect_joins()
print(pm.generate_cutlist())
print(pm.generate_materials_list())
pm.save_design("mesa_juan.json")
```

---

## 📊 Ejemplo de Salida

### Despiece
```
======================================================================
DESPIECE - MESA_ESCRITORIO
======================================================================

1. PANEL/TABLERO
   Dimensiones: 120.0 × 60.0 × 2.5 cm
   Cantidad: 1 (tapa)
   Especificaciones:
     • Material: Pino finger 25mm
     • Acabado: Aceite natural

2. PATA
   Dimensiones: 4.0 × 4.0 × 70.0 cm
   Cantidad: 4 (pata1, pata2, pata3, pata4)
   Especificaciones:
     • Material: Eucalipto 40×40mm
...
```

### Lista de Materiales
```
======================================================================
LISTA DE MATERIALES - MESA_ESCRITORIO
======================================================================

▸ Pino finger 25mm
  Área total: 0.720 m² (7200.0 cm²)
  Volumen total: 0.0180 m³

▸ Eucalipto 40×40mm
  Longitud total: 0.700 m (70.0 cm)
  Volumen total: 0.0011 m³
...
```

---

## 🔧 API Completa

### Componentes
```python
add_panel(x, y, z, width, depth, thickness, name)
add_leg(x, y, z, width, depth, height, name, shape='rectangular')
add_drawer(x, y, z, width, depth, height, name)
```

### Anotaciones
```python
annotate(component, key, value, cutlist=False)
# cutlist=True → Aparece en despiece
# cutlist=False → Nota interna
```

### Medición
```python
measure(comp1, comp2)
measure_points(x1, y1, z1, x2, y2, z2)
save_last_measurement(name)
list_measurements()
```

### Transformaciones
```python
copy_component(component, x, y, z, new_name)
mirror_component(component, axis, center, new_name)
move(target, dx, dy, dz)  # componente o grupo
```

### Agrupamiento
```python
group(*components, name)
ungroup(group_name, recursive=False)
list_groups()
```

### Documentación
```python
detect_joins(tolerance=0.01)
list_joins()
generate_cutlist()
generate_materials_list()
```

---

## 📚 Documentación

- [PROTOTIPEADOR_COMPLETO.md](PROTOTIPEADOR_COMPLETO.md) - Documentación completa con ejemplos

---

## 🧪 Tests

```bash
python prototipeador_muebles.py
```

---

## 🛣️ Roadmap

- ✅ **Fase 1**: Core (componentes, anotaciones, persistencia)
- ✅ **Fase 2**: Transformaciones (medición, copiar, agrupar)
- ✅ **Fase 3**: Documentación (despiece, materiales, uniones)
- 🚧 **Fase 4**: GUI + PDF (próximamente)
  - Interfaz gráfica
  - Vista 3D interactiva
  - Cursor de medición
  - Generación PDF con esquemas

---

## 🔗 Origen

Fork conceptual de [Room Designer](https://github.com/TU-USUARIO/room-designer) - Adaptado para diseño de muebles individuales con documentación técnica.

---

## ✅ Estado del Proyecto

**Versión**: 1.0 (Core completo)  
**Estado**: Funcional, Fases 1-3 completadas  
**Desarrollo**: Activo

---

**Prototipeador de Muebles v1.0** - Diseño rápido con clientes + Documentación técnica 🪑✨
