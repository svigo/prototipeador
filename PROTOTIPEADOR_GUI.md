# 🪑 Prototipeador de Muebles - GUI v1.0

## 🎉 FASE 4 PARCIAL COMPLETADA

Interfaz gráfica con vista 3D y comandos interactivos.

---

## 🚀 Cómo Usar

```bash
python prototipeador_gui.py
```

Se abre una ventana con:
- **Vista 3D** del mueble (isométrica)
- **Consola de comandos** en terminal

---

## 📋 Comandos Rápidos

### Crear Mueble
```bash
>>> nuevo mesa_escritorio
>>> n escritorio            # Alias corto
```

### Agregar Componentes
```bash
# Panel
>>> panel 0 0 0.7 1.2 0.6 0.025 tapa
>>> pa 0 0 0.7 1.2 0.6 tapa              # Grosor por defecto 18mm

# Pata rectangular
>>> pata 0.05 0.05 0 0.04 0.04 0.7 pata1
>>> pt 0.05 0.05 0 0.04 0.04 0.7 pata1   # Alias

# Pata cilíndrica
>>> pata 0 0 0 0.05 0.05 0.7 pata_cil cylindrical

# Cajón
>>> cajon 0.3 0.1 0.4 0.6 0.45 0.12 cajon1
>>> cj 0.3 0.1 0.4 0.6 0.45 0.12 cajon1  # Alias
```

### Anotar
```bash
# Para despiece
>>> anotar tapa material Pino finger 25mm despiece
>>> anotar tapa acabado Lacar blanco despiece
>>> an tapa material Pino 18mm despiece  # Alias

# Notas internas (no aparecen en despiece)
>>> anotar tapa nota_cliente Indeciso con color
```

### Medir
```bash
# Entre componentes
>>> medir tapa pata1
>>> md tapa pata1                    # Alias
# Te pregunta si guardar

# Entre puntos
>>> medir_puntos 0 0 0 1.2 0.6 0.7
```

### Transformar
```bash
# Copiar
>>> copiar pata1 1.11 0.05 0 pata2
>>> cp pata1 1.11 0.05 0 pata2       # Alias

# Simetrizar
>>> simetrizar pata1 y 0.3 pata3
>>> sm pata1 y 0.3 pata3             # Alias

# Mover
>>> mover tapa 0.1 0 0
>>> mv tapa 0.1 0 0                  # Alias
```

### Agrupar
```bash
# Crear grupo
>>> agrupar pata1 pata2 pata3 pata4 nombre=patas
>>> ag pata1 pata2 pata3 pata4 nombre=patas     # Alias

# Desagrupar
>>> desagrupar patas
>>> dg patas recursivo               # Alias + recursivo
```

### Documentación
```bash
# Detectar uniones
>>> detectar_uniones
>>> du                               # Alias

# Generar despiece
>>> despiece
>>> dp                               # Alias

# Lista de materiales
>>> materiales
>>> mt                               # Alias
```

### Archivos
```bash
# Guardar
>>> guardar mesa_juan.json
>>> g mesa_juan.json                 # Alias
>>> g                                # Usa nombre del mueble

# Cargar
>>> cargar mesa_juan.json
>>> c mesa_juan.json                 # Alias
```

### Utilidades
```bash
>>> listar                           # Ver componentes
>>> ls                               # Alias
>>> listar_grupos                    # Ver grupos
>>> lg                               # Alias
>>> listar_medidas                   # Ver medidas guardadas
>>> lm                               # Alias
>>> ver                              # Actualizar vista 3D
>>> v                                # Alias
>>> ayuda                            # Ver todos los comandos
>>> h                                # Alias
>>> ayuda panel                      # Ayuda de comando específico
>>> salir                            # Cerrar programa
>>> q                                # Alias
```

---

## 🎨 Ejemplo Completo

```bash
# Ejecutar
python prototipeador_gui.py

# En la consola:
>>> nuevo mesa_escritorio

# Tapa
>>> panel 0 0 0.7 1.2 0.6 0.025 tapa
>>> anotar tapa material Pino finger 25mm despiece
>>> anotar tapa acabado Aceite natural despiece

# Patas (copiar y simetrizar)
>>> pata 0.05 0.05 0 0.04 0.04 0.7 pata1
>>> anotar pata1 material Eucalipto 40x40mm despiece

>>> copiar pata1 1.11 0.05 0 pata2
>>> simetrizar pata1 y 0.3 pata3
>>> simetrizar pata2 y 0.3 pata4

# Cajón
>>> cajon 0.3 0.1 0.4 0.6 0.45 0.12 cajon_central
>>> anotar cajon_central_frente material MDF 15mm despiece
>>> anotar cajon_central_fondo material Terciado 6mm despiece

# Agrupar
>>> agrupar pata1 pata2 pata3 pata4 nombre=patas
>>> agrupar tapa patas nombre=estructura

# Medir
>>> medir tapa pata1
# Te pregunta si guardar → escribe: altura_mesa

# Documentar
>>> detectar_uniones
>>> despiece
>>> materiales

# Guardar
>>> guardar mesa_escritorio.json
```

---

## 🖼️ Vista 3D

La ventana muestra:
- **Componentes** en colores:
  - Marrón oscuro: Paneles
  - Marrón claro: Patas
  - Beige: Piezas de cajón
- **Etiquetas** con nombres
- **Ejes** X, Y, Z en metros
- **Vista isométrica** (puede rotarse con el mouse)

---

## ✨ Características de la GUI

### ✅ Implementado
- Vista 3D interactiva
- Actualización automática al agregar componentes
- Todos los comandos del core
- Colores por tipo de componente
- Etiquetas de componentes
- Patas cilíndricas renderizadas
- Prompt para guardar medidas

### 🚧 Pendiente (Fase 4 completa)
- Cursor interactivo para medir visualmente
- Generación PDF con ReportLab
- Exportación STL/OBJ
- Botones para funciones comunes

---

## 📊 Comandos Disponibles

### Componentes (3)
- `panel` / `pa` - Agregar panel
- `pata` / `pt` - Agregar pata
- `cajon` / `cj` - Agregar cajón

### Anotaciones (1)
- `anotar` / `an` - Anotar componente

### Medición (3)
- `medir` / `md` - Medir entre componentes
- `medir_puntos` - Medir entre puntos
- `guardar_medida` / `gm` - Guardar última medida

### Transformaciones (3)
- `copiar` / `cp` - Copiar componente
- `simetrizar` / `sm` - Simetrizar componente
- `mover` / `mv` - Mover componente/grupo

### Agrupamiento (2)
- `agrupar` / `ag` - Crear grupo
- `desagrupar` / `dg` - Desagrupar

### Documentación (3)
- `detectar_uniones` / `du` - Detectar uniones
- `despiece` / `dp` - Generar despiece
- `materiales` / `mt` - Lista de materiales

### Archivos (3)
- `nuevo` / `n` - Nuevo mueble
- `guardar` / `g` - Guardar diseño
- `cargar` / `c` - Cargar diseño

### Utilidades (6)
- `listar` / `ls` - Listar componentes
- `listar_grupos` / `lg` - Listar grupos
- `listar_medidas` / `lm` - Listar medidas
- `listar_uniones` / `lu` - Listar uniones
- `ver` / `v` - Actualizar vista
- `ayuda` / `h` - Ayuda

### Sistema (1)
- `salir` / `q` - Cerrar programa

**Total: 23 comandos + aliases**

---

## 🎯 Ventajas vs Código Puro

| Aspecto | Código Python | GUI |
|---------|---------------|-----|
| Visualización | No | ✅ Vista 3D en tiempo real |
| Comandos | Código | ✅ Texto natural |
| Feedback | Texto | ✅ Visual + texto |
| Aprendizaje | Alto | ✅ Bajo (comandos simples) |
| Edición | Manual | ✅ Comandos cortos |

---

## 💡 Tips

1. **Usa aliases** para escribir más rápido: `pa` en vez de `panel`
2. **Medición con prompt**: Al medir, escribe nombre o Enter para no guardar
3. **Agrupamiento**: Útil para mover estructuras completas
4. **Vista**: Si no se actualiza, usa `ver` o `v`
5. **Ayuda contextual**: `ayuda panel` te muestra solo ese comando

---

## 🐛 Solución de Problemas

### "No hay mueble activo"
```bash
>>> nuevo mi_mueble
```

### La vista no se actualiza
```bash
>>> ver
```

### Cerrar ventana sin salir del programa
```bash
>>> salir
```

---

## 🛣️ Roadmap Fase 4 Completa

### ✅ Implementado
- GUI con vista 3D
- Todos los comandos del core
- Renderizado de todos los tipos de componentes
- Sistema de aliases

### 🚧 Pendiente
- Cursor interactivo para medir (click en vista 3D)
- Generación PDF con ReportLab
- Exportación STL/OBJ
- Panel lateral con botones
- Vista múltiple (planta + lateral + 3D)

---

**Prototipeador de Muebles GUI v1.0** - Diseño visual con clientes 🪑✨

**Siguiente**: PDF con ReportLab (esquemas 2D + cotas + isométrica)
