#!/usr/bin/env python3
"""
Prototipeador de Muebles v1.0
Sistema para diseñar muebles con componentes, medir, anotar y generar documentación técnica
"""

import json
import math
from typing import List, Dict, Tuple, Optional, Any

class PrototipeadorMuebles:
    """Prototipeador de muebles con componentes, medición y documentación"""
    
    # Configuración de grosores por defecto
    DEFAULT_PANEL_THICKNESS = 0.018  # 18mm tableros estándar
    DEFAULT_DRAWER_WALL_THICKNESS = 0.015  # 15mm paredes cajón
    DEFAULT_DRAWER_BOTTOM_THICKNESS = 0.006  # 6mm fondo cajón (terciado)
    
    def __init__(self, furniture_name="mueble"):
        """
        Inicializa un nuevo mueble
        
        Args:
            furniture_name: Nombre del mueble a diseñar
        """
        self.name = furniture_name
        self.components = []           # Lista de componentes
        self.groups = {}               # {group_name: [component_names]}
        self.annotations = {}          # {comp_name: {key: (value, is_cutlist)}}
        self.measurements = {}         # {name: distance}
        self.last_measurement = None   # Última medición para guardar
        self.joins = []                # Lista de uniones detectadas
        
        # Callbacks para actualización de visualización (GUI)
        self.update_callback = None
    
    def set_update_callback(self, callback):
        """Establece callback para actualizar visualización"""
        self.update_callback = callback
    
    def _trigger_update(self):
        """Dispara actualización de visualización si hay callback"""
        if self.update_callback:
            self.update_callback()
    
    def _validate_unique_name(self, name):
        """Valida que el nombre no esté en uso"""
        existing = [c['name'] for c in self.components]
        if name in existing:
            counter = 1
            new_name = f"{name}_{counter}"
            while new_name in existing:
                counter += 1
                new_name = f"{name}_{counter}"
            return new_name
        return name
    
    # ==================== COMPONENTES BÁSICOS ====================
    
    def add_panel(self, x, y, z, width, depth, thickness=None, name="panel", 
                  from_component=None, offset=None):
        """
        Agrega un panel/tablero rectangular
        
        Args:
            x, y, z: Posición (esquina inferior frontal izquierda)
            width: Ancho (eje X)
            depth: Profundidad (eje Y)
            thickness: Grosor (eje Z) - default 18mm
            name: Nombre del componente
            from_component: Nombre del componente desde el cual posicionar
            offset: [dx, dy, dz] offset desde from_component
        
        Returns:
            Mensaje confirmando la creación
        """
        name = self._validate_unique_name(name)
        
        # Calcular posición final
        if from_component and offset:
            base = self._get_component(from_component)
            if base:
                x = base['x'] + offset[0]
                y = base['y'] + offset[1]
                z = base['z'] + offset[2]
        
        if thickness is None:
            thickness = self.DEFAULT_PANEL_THICKNESS
        
        component = {
            'type': 'panel',
            'name': name,
            'x': x, 'y': y, 'z': z,
            'width': width,
            'depth': depth,
            'thickness': thickness
        }
        
        self.components.append(component)
        self._trigger_update()
        
        msg = f"✓ Panel '{name}' agregado: {width*100:.1f}×{depth*100:.1f}×{thickness*100:.1f}cm en ({x:.2f}, {y:.2f}, {z:.2f})"
        if from_component:
            msg += f"\n  Relativo a: {from_component}"
        return msg
    
    def add_leg(self, x, y, z, width, depth, height, name="pata", shape='rectangular',
                from_component=None, offset=None):
        """
        Agrega una pata (rectangular o cilíndrica)
        
        Args:
            x, y, z: Posición (base inferior)
            width: Ancho/diámetro (eje X)
            depth: Profundidad (eje Y) - ignorado si cilíndrica
            height: Altura (eje Z)
            name: Nombre del componente
            shape: 'rectangular' o 'cylindrical'
            from_component: Componente base para posicionamiento relativo
            offset: [dx, dy, dz] offset
        
        Returns:
            Mensaje confirmando la creación
        """
        name = self._validate_unique_name(name)
        
        # Calcular posición final
        if from_component and offset:
            base = self._get_component(from_component)
            if base:
                x = base['x'] + offset[0]
                y = base['y'] + offset[1]
                z = base['z'] + offset[2]
        
        component = {
            'type': 'leg',
            'name': name,
            'x': x, 'y': y, 'z': z,
            'width': width,
            'depth': depth if shape == 'rectangular' else width,
            'height': height,
            'shape': shape
        }
        
        self.components.append(component)
        self._trigger_update()
        
        if shape == 'cylindrical':
            return f"✓ Pata '{name}' agregada: Ø{width*100:.1f}×{height*100:.1f}cm en ({x:.2f}, {y:.2f}, {z:.2f})"
        else:
            return f"✓ Pata '{name}' agregada: {width*100:.1f}×{depth*100:.1f}×{height*100:.1f}cm en ({x:.2f}, {y:.2f}, {z:.2f})"
    
    def add_drawer(self, x, y, z, width, depth, height, name="cajon",
                   wall_thickness=None, bottom_thickness=None):
        """
        Agrega un cajón (genera automáticamente 5 componentes)
        
        Args:
            x, y, z: Posición del cajón (esquina exterior frontal inferior)
            width: Ancho exterior (eje X)
            depth: Profundidad exterior (eje Y)
            height: Altura exterior (eje Z)
            name: Nombre base del cajón
            wall_thickness: Grosor de paredes/frente (default 15mm)
            bottom_thickness: Grosor del fondo (default 6mm)
        
        Returns:
            Mensaje confirmando la creación
        """
        name = self._validate_unique_name(name)
        
        if wall_thickness is None:
            wall_thickness = self.DEFAULT_DRAWER_WALL_THICKNESS
        if bottom_thickness is None:
            bottom_thickness = self.DEFAULT_DRAWER_BOTTOM_THICKNESS
        
        # Dimensiones internas
        w_int = width - 2 * wall_thickness
        d_int = depth - 2 * wall_thickness
        h_int = height - bottom_thickness
        
        # Componentes del cajón
        components_created = []
        
        # 1. Frente
        frente_name = f"{name}_frente"
        frente = {
            'type': 'drawer_part',
            'name': self._validate_unique_name(frente_name),
            'parent_drawer': name,
            'part_type': 'front',
            'x': x, 'y': y, 'z': z + bottom_thickness,
            'width': width,
            'depth': wall_thickness,
            'thickness': h_int
        }
        self.components.append(frente)
        components_created.append(frente['name'])
        
        # 2. Trasera
        trasera_name = f"{name}_trasera"
        trasera = {
            'type': 'drawer_part',
            'name': self._validate_unique_name(trasera_name),
            'parent_drawer': name,
            'part_type': 'back',
            'x': x, 'y': y + depth - wall_thickness, 'z': z + bottom_thickness,
            'width': width,
            'depth': wall_thickness,
            'thickness': h_int
        }
        self.components.append(trasera)
        components_created.append(trasera['name'])
        
        # 3. Lateral izquierdo
        lat_izq_name = f"{name}_lat_izq"
        lat_izq = {
            'type': 'drawer_part',
            'name': self._validate_unique_name(lat_izq_name),
            'parent_drawer': name,
            'part_type': 'side',
            'x': x, 'y': y + wall_thickness, 'z': z + bottom_thickness,
            'width': wall_thickness,
            'depth': d_int,
            'thickness': h_int
        }
        self.components.append(lat_izq)
        components_created.append(lat_izq['name'])
        
        # 4. Lateral derecho
        lat_der_name = f"{name}_lat_der"
        lat_der = {
            'type': 'drawer_part',
            'name': self._validate_unique_name(lat_der_name),
            'parent_drawer': name,
            'part_type': 'side',
            'x': x + width - wall_thickness, 'y': y + wall_thickness, 'z': z + bottom_thickness,
            'width': wall_thickness,
            'depth': d_int,
            'thickness': h_int
        }
        self.components.append(lat_der)
        components_created.append(lat_der['name'])
        
        # 5. Fondo
        fondo_name = f"{name}_fondo"
        fondo = {
            'type': 'drawer_part',
            'name': self._validate_unique_name(fondo_name),
            'parent_drawer': name,
            'part_type': 'bottom',
            'x': x, 'y': y, 'z': z,
            'width': width,
            'depth': depth,
            'thickness': bottom_thickness
        }
        self.components.append(fondo)
        components_created.append(fondo['name'])
        
        # Anotar sugerencias de material
        self.annotations[fondo['name']] = {
            'material': ('Terciado 6mm (sugerido)', False)
        }
        
        self._trigger_update()
        
        return f"✓ Cajón '{name}' creado: {width*100:.1f}×{depth*100:.1f}×{height*100:.1f}cm\n  Componentes: {', '.join(components_created)}"
    
    # ==================== ANOTACIONES ====================
    
    def annotate(self, component_name, key, value, cutlist=False):
        """
        Agrega una anotación a un componente
        
        Args:
            component_name: Nombre del componente
            key: Clave de la anotación (ej: 'material', 'acabado')
            value: Valor de la anotación
            cutlist: Si True, aparece en despiece (default: False)
        
        Returns:
            Mensaje confirmando la anotación
        """
        if not self._get_component(component_name):
            return f"❌ Error: Componente '{component_name}' no encontrado"
        
        if component_name not in self.annotations:
            self.annotations[component_name] = {}
        
        self.annotations[component_name][key] = (value, cutlist)
        
        tipo = "despiece" if cutlist else "nota interna"
        return f"✓ Anotación agregada a '{component_name}': {key}={value} ({tipo})"
    
    def get_annotations(self, component_name, cutlist_only=False):
        """Obtiene anotaciones de un componente"""
        if component_name not in self.annotations:
            return {}
        
        annots = self.annotations[component_name]
        if cutlist_only:
            return {k: v[0] for k, v in annots.items() if v[1]}
        return {k: v[0] for k, v in annots.items()}
    
    # ==================== HELPERS ====================
    
    def _get_component(self, name):
        """Obtiene un componente por nombre"""
        for comp in self.components:
            if comp['name'] == name:
                return comp
        return None
    
    def _get_component_bounds(self, comp):
        """Obtiene bounds (min, max) de un componente"""
        if comp['type'] in ['panel', 'drawer_part']:
            return {
                'min': (comp['x'], comp['y'], comp['z']),
                'max': (comp['x'] + comp['width'], 
                       comp['y'] + comp['depth'], 
                       comp['z'] + comp['thickness'])
            }
        elif comp['type'] == 'leg':
            return {
                'min': (comp['x'], comp['y'], comp['z']),
                'max': (comp['x'] + comp['width'],
                       comp['y'] + comp['depth'],
                       comp['z'] + comp['height'])
            }
        return None
    
    def list_components(self):
        """Lista todos los componentes"""
        if not self.components:
            return "No hay componentes en el mueble"
        
        result = f"\n{'='*70}\nCOMPONENTES - {self.name}\n{'='*70}\n"
        
        for comp in self.components:
            comp_type = comp['type']
            name = comp['name']
            
            if comp_type == 'panel':
                dims = f"{comp['width']*100:.1f}×{comp['depth']*100:.1f}×{comp['thickness']*100:.1f}cm"
            elif comp_type == 'leg':
                if comp.get('shape') == 'cylindrical':
                    dims = f"Ø{comp['width']*100:.1f}×{comp['height']*100:.1f}cm"
                else:
                    dims = f"{comp['width']*100:.1f}×{comp['depth']*100:.1f}×{comp['height']*100:.1f}cm"
            elif comp_type == 'drawer_part':
                dims = f"{comp['width']*100:.1f}×{comp['depth']*100:.1f}×{comp['thickness']*100:.1f}cm"
                parent = comp.get('parent_drawer', 'N/A')
                result += f"\n  {name} ({comp_type} - {parent}): {dims}"
                continue
            else:
                dims = "N/A"
            
            result += f"\n  {name} ({comp_type}): {dims}"
            
            # Mostrar anotaciones si existen
            if name in self.annotations:
                annots = self.get_annotations(name)
                if annots:
                    result += "\n    Anotaciones:"
                    for k, v in annots.items():
                        result += f"\n      - {k}: {v}"
        
        return result
    
    # ==================== GUARDAR/CARGAR ====================
    
    def save_design(self, filename="mueble.json"):
        """Guarda el diseño en JSON"""
        data = {
            'furniture_name': self.name,
            'components': self.components,
            'groups': self.groups,
            'annotations': {
                k: {key: list(val) for key, val in v.items()} 
                for k, v in self.annotations.items()
            },
            'measurements': self.measurements,
            'joins': self.joins
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return f"✓ Diseño guardado en {filename}"
    
    def load_design(self, filename="mueble.json"):
        """Carga un diseño desde JSON"""
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.name = data.get('furniture_name', 'mueble')
        self.components = data.get('components', [])
        self.groups = data.get('groups', {})
        self.annotations = {
            k: {key: tuple(val) for key, val in v.items()}
            for k, v in data.get('annotations', {}).items()
        }
        self.measurements = data.get('measurements', {})
        self.joins = data.get('joins', [])
        
        self._trigger_update()
        
        return f"✓ Diseño cargado desde {filename}\n  Mueble: {self.name}\n  Componentes: {len(self.components)}"
    
    # ==================== MEDICIÓN ====================
    
    def measure(self, comp1_name, comp2_name=None):
        """
        Mide distancia entre dos componentes
        
        Args:
            comp1_name: Primer componente
            comp2_name: Segundo componente (opcional para distancia desde origen)
        
        Returns:
            Tupla (distancia, delta_x, delta_y, delta_z)
        """
        comp1 = self._get_component(comp1_name)
        if not comp1:
            return f"❌ Error: Componente '{comp1_name}' no encontrado"
        
        # Calcular centro del componente 1
        bounds1 = self._get_component_bounds(comp1)
        center1 = (
            (bounds1['min'][0] + bounds1['max'][0]) / 2,
            (bounds1['min'][1] + bounds1['max'][1]) / 2,
            (bounds1['min'][2] + bounds1['max'][2]) / 2
        )
        
        if comp2_name:
            comp2 = self._get_component(comp2_name)
            if not comp2:
                return f"❌ Error: Componente '{comp2_name}' no encontrado"
            
            bounds2 = self._get_component_bounds(comp2)
            center2 = (
                (bounds2['min'][0] + bounds2['max'][0]) / 2,
                (bounds2['min'][1] + bounds2['max'][1]) / 2,
                (bounds2['min'][2] + bounds2['max'][2]) / 2
            )
        else:
            # Distancia desde origen
            center2 = (0, 0, 0)
        
        # Calcular distancia
        dx = center2[0] - center1[0]
        dy = center2[1] - center1[1]
        dz = center2[2] - center1[2]
        
        distance = math.sqrt(dx**2 + dy**2 + dz**2)
        
        # Guardar como última medición
        self.last_measurement = {
            'distance': distance,
            'dx': dx,
            'dy': dy,
            'dz': dz,
            'comp1': comp1_name,
            'comp2': comp2_name
        }
        
        return (distance, dx, dy, dz)
    
    def measure_points(self, x1, y1, z1, x2, y2, z2):
        """
        Mide distancia entre dos puntos arbitrarios
        
        Returns:
            Tupla (distancia, delta_x, delta_y, delta_z)
        """
        dx = x2 - x1
        dy = y2 - y1
        dz = z2 - z1
        
        distance = math.sqrt(dx**2 + dy**2 + dz**2)
        
        # Guardar como última medición
        self.last_measurement = {
            'distance': distance,
            'dx': dx,
            'dy': dy,
            'dz': dz,
            'point1': (x1, y1, z1),
            'point2': (x2, y2, z2)
        }
        
        return (distance, dx, dy, dz)
    
    def save_last_measurement(self, name):
        """Guarda la última medición con un nombre"""
        if not self.last_measurement:
            return "❌ Error: No hay medición previa para guardar"
        
        self.measurements[name] = self.last_measurement['distance']
        return f"✓ Medida '{name}' guardada: {self.last_measurement['distance']:.3f}m"
    
    def list_measurements(self):
        """Lista todas las medidas guardadas"""
        if not self.measurements:
            return "No hay medidas guardadas"
        
        result = "\nMEDIDAS GUARDADAS:\n"
        for name, value in self.measurements.items():
            result += f"  - {name}: {value:.3f}m ({value*100:.1f}cm)\n"
        return result
    
    # ==================== TRANSFORMACIONES ====================
    
    def copy_component(self, component_name, x, y, z, new_name):
        """
        Copia un componente a una nueva posición
        
        Args:
            component_name: Componente a copiar
            x, y, z: Nueva posición
            new_name: Nombre de la copia
        
        Returns:
            Mensaje confirmando la copia
        """
        original = self._get_component(component_name)
        if not original:
            return f"❌ Error: Componente '{component_name}' no encontrado"
        
        # Crear copia
        new_comp = original.copy()
        new_comp['name'] = self._validate_unique_name(new_name)
        new_comp['x'] = x
        new_comp['y'] = y
        new_comp['z'] = z
        
        self.components.append(new_comp)
        
        # Copiar anotaciones si existen
        if component_name in self.annotations:
            self.annotations[new_comp['name']] = self.annotations[component_name].copy()
        
        self._trigger_update()
        
        return f"✓ Componente '{component_name}' copiado a '{new_comp['name']}' en ({x:.2f}, {y:.2f}, {z:.2f})"
    
    def mirror_component(self, component_name, axis, center, new_name=None):
        """
        Crea una copia simétrica de un componente
        
        Args:
            component_name: Componente a simetrizar
            axis: 'x', 'y' o 'z'
            center: Punto de simetría en el eje especificado
            new_name: Nombre de la copia (opcional)
        
        Returns:
            Mensaje confirmando la operación
        """
        original = self._get_component(component_name)
        if not original:
            return f"❌ Error: Componente '{component_name}' no encontrado"
        
        if axis not in ['x', 'y', 'z']:
            return f"❌ Error: Eje debe ser 'x', 'y' o 'z'"
        
        # Calcular posición simétrica
        new_comp = original.copy()
        
        if new_name:
            new_comp['name'] = self._validate_unique_name(new_name)
        else:
            new_comp['name'] = self._validate_unique_name(f"{component_name}_simetrico")
        
        # Obtener dimensión en el eje de simetría
        if axis == 'x':
            dim = original.get('width', 0)
            new_comp['x'] = 2 * center - original['x'] - dim
        elif axis == 'y':
            dim = original.get('depth', 0)
            new_comp['y'] = 2 * center - original['y'] - dim
        else:  # z
            if original['type'] == 'panel' or original['type'] == 'drawer_part':
                dim = original.get('thickness', 0)
            else:
                dim = original.get('height', 0)
            new_comp['z'] = 2 * center - original['z'] - dim
        
        self.components.append(new_comp)
        
        # Copiar anotaciones
        if component_name in self.annotations:
            self.annotations[new_comp['name']] = self.annotations[component_name].copy()
        
        self._trigger_update()
        
        return f"✓ Componente '{component_name}' simetrizado en eje {axis} → '{new_comp['name']}'"
    
    def move(self, target, dx, dy, dz):
        """
        Mueve un componente o grupo
        
        Args:
            target: Nombre del componente o grupo
            dx, dy, dz: Desplazamiento
        
        Returns:
            Mensaje confirmando el movimiento
        """
        # Verificar si es un grupo
        if target in self.groups:
            moved = 0
            for comp_name in self._get_all_group_components(target):
                comp = self._get_component(comp_name)
                if comp:
                    comp['x'] += dx
                    comp['y'] += dy
                    comp['z'] += dz
                    moved += 1
            
            self._trigger_update()
            return f"✓ Grupo '{target}' movido ({moved} componentes) → Δ({dx:.2f}, {dy:.2f}, {dz:.2f})"
        
        # Es un componente individual
        comp = self._get_component(target)
        if not comp:
            return f"❌ Error: '{target}' no encontrado (ni componente ni grupo)"
        
        comp['x'] += dx
        comp['y'] += dy
        comp['z'] += dz
        
        self._trigger_update()
        
        return f"✓ Componente '{target}' movido → ({comp['x']:.2f}, {comp['y']:.2f}, {comp['z']:.2f})"
    
    # ==================== AGRUPAMIENTO ====================
    
    def group(self, *component_names, name):
        """
        Agrupa componentes
        
        Args:
            *component_names: Nombres de componentes a agrupar
            name: Nombre del grupo
        
        Returns:
            Mensaje confirmando la agrupación
        """
        if name in self.groups:
            return f"❌ Error: El grupo '{name}' ya existe"
        
        # Validar que todos los componentes existen
        valid_comps = []
        for comp_name in component_names:
            # Puede ser un componente o un grupo
            if self._get_component(comp_name):
                valid_comps.append(comp_name)
            elif comp_name in self.groups:
                # Es un grupo, agregarlo como tal
                valid_comps.append(comp_name)
            else:
                return f"❌ Error: '{comp_name}' no encontrado"
        
        if not valid_comps:
            return "❌ Error: No hay componentes válidos para agrupar"
        
        self.groups[name] = valid_comps
        
        return f"✓ Grupo '{name}' creado con {len(valid_comps)} elementos"
    
    def ungroup(self, group_name, recursive=False):
        """
        Desagrupa un grupo
        
        Args:
            group_name: Nombre del grupo
            recursive: Si True, desagrupa también subgrupos
        
        Returns:
            Mensaje confirmando la desagrupación
        """
        if group_name not in self.groups:
            return f"❌ Error: Grupo '{group_name}' no encontrado"
        
        members = self.groups[group_name]
        
        # Si es recursivo, desagrupar también los subgrupos
        if recursive:
            for member in members:
                if member in self.groups:
                    self.ungroup(member, recursive=True)
        
        del self.groups[group_name]
        
        msg = f"✓ Grupo '{group_name}' desagrupado"
        if recursive:
            msg += " (recursivo)"
        
        return msg
    
    def list_groups(self):
        """Lista todos los grupos"""
        if not self.groups:
            return "No hay grupos creados"
        
        result = "\nGRUPOS:\n"
        for group_name, members in self.groups.items():
            result += f"\n  {group_name}:\n"
            for member in members:
                if member in self.groups:
                    result += f"    - {member} (grupo)\n"
                else:
                    result += f"    - {member}\n"
        
        return result
    
    def _get_all_group_components(self, group_name):
        """Obtiene todos los componentes de un grupo, incluyendo subgrupos (recursivo)"""
        if group_name not in self.groups:
            return []
        
        all_comps = []
        for member in self.groups[group_name]:
            if member in self.groups:
                # Es un subgrupo, expandir recursivamente
                all_comps.extend(self._get_all_group_components(member))
            else:
                # Es un componente
                all_comps.append(member)
        
        return all_comps
    
    # ==================== DETECCIÓN DE UNIONES ====================
    
    def detect_joins(self, tolerance=0.01):
        """
        Detecta automáticamente uniones entre componentes que se tocan
        
        Args:
            tolerance: Tolerancia para considerar que dos componentes se tocan (metros)
        
        Returns:
            Mensaje con número de uniones detectadas
        """
        self.joins = []
        
        for i, comp1 in enumerate(self.components):
            bounds1 = self._get_component_bounds(comp1)
            if not bounds1:
                continue
            
            for comp2 in self.components[i+1:]:
                bounds2 = self._get_component_bounds(comp2)
                if not bounds2:
                    continue
                
                # Verificar si se tocan en alguna cara
                touching = False
                join_points = []
                
                # Verificar contacto en cada eje
                for axis in range(3):  # 0=x, 1=y, 2=z
                    # Cara superior de comp1 con cara inferior de comp2
                    if abs(bounds1['max'][axis] - bounds2['min'][axis]) < tolerance:
                        # Verificar solapamiento en otros dos ejes
                        other_axes = [j for j in range(3) if j != axis]
                        overlap = True
                        for other in other_axes:
                            if (bounds1['max'][other] < bounds2['min'][other] - tolerance or
                                bounds1['min'][other] > bounds2['max'][other] + tolerance):
                                overlap = False
                                break
                        
                        if overlap:
                            touching = True
                            # Punto de unión aproximado (centro del área de contacto)
                            point = [0, 0, 0]
                            point[axis] = bounds1['max'][axis]
                            for other in other_axes:
                                point[other] = (max(bounds1['min'][other], bounds2['min'][other]) + 
                                               min(bounds1['max'][other], bounds2['max'][other])) / 2
                            join_points.append(tuple(point))
                    
                    # Cara inferior de comp1 con cara superior de comp2
                    if abs(bounds1['min'][axis] - bounds2['max'][axis]) < tolerance:
                        other_axes = [j for j in range(3) if j != axis]
                        overlap = True
                        for other in other_axes:
                            if (bounds1['max'][other] < bounds2['min'][other] - tolerance or
                                bounds1['min'][other] > bounds2['max'][other] + tolerance):
                                overlap = False
                                break
                        
                        if overlap:
                            touching = True
                            point = [0, 0, 0]
                            point[axis] = bounds1['min'][axis]
                            for other in other_axes:
                                point[other] = (max(bounds1['min'][other], bounds2['min'][other]) + 
                                               min(bounds1['max'][other], bounds2['max'][other])) / 2
                            join_points.append(tuple(point))
                
                if touching and join_points:
                    self.joins.append({
                        'comp1': comp1['name'],
                        'comp2': comp2['name'],
                        'points': join_points
                    })
        
        return f"✓ Detección completada: {len(self.joins)} uniones encontradas"
    
    def list_joins(self):
        """Lista todas las uniones detectadas"""
        if not self.joins:
            return "No hay uniones detectadas. Ejecuta detect_joins() primero."
        
        result = f"\nUNIONES DETECTADAS ({len(self.joins)}):\n"
        for i, join in enumerate(self.joins, 1):
            result += f"\n{i}. {join['comp1']} ↔ {join['comp2']}\n"
            for point in join['points']:
                result += f"   Punto: ({point[0]:.3f}, {point[1]:.3f}, {point[2]:.3f})\n"
        
        return result
    
    # ==================== DESPIECE Y LISTA DE MATERIALES ====================
    
    def generate_cutlist(self):
        """
        Genera despiece completo con todas las piezas y sus especificaciones
        
        Returns:
            String con el despiece formateado
        """
        if not self.components:
            return "No hay componentes para generar despiece"
        
        # Agrupar componentes por tipo y contar repeticiones
        pieces = {}
        piece_counter = 1
        
        for comp in self.components:
            # Crear clave única por dimensiones y tipo
            comp_type = comp['type']
            
            if comp_type == 'panel' or comp_type == 'drawer_part':
                dims = (comp['width'], comp['depth'], comp['thickness'])
                key = f"{comp_type}_{dims}"
            elif comp_type == 'leg':
                if comp.get('shape') == 'cylindrical':
                    dims = (comp['width'], comp['height'])
                    key = f"leg_cyl_{dims}"
                else:
                    dims = (comp['width'], comp['depth'], comp['height'])
                    key = f"leg_rect_{dims}"
            else:
                continue
            
            if key not in pieces:
                pieces[key] = {
                    'number': piece_counter,
                    'type': comp_type,
                    'dims': dims,
                    'shape': comp.get('shape'),
                    'components': [],
                    'annotations': {}
                }
                piece_counter += 1
            
            pieces[key]['components'].append(comp['name'])
            
            # Agregar anotaciones de despiece
            if comp['name'] in self.annotations:
                annots = self.get_annotations(comp['name'], cutlist_only=True)
                if annots:
                    # Usar anotaciones del primer componente de este tipo
                    if not pieces[key]['annotations']:
                        pieces[key]['annotations'] = annots
        
        # Generar despiece
        result = f"\n{'='*70}\n"
        result += f"DESPIECE - {self.name.upper()}\n"
        result += f"{'='*70}\n\n"
        
        for key, piece in pieces.items():
            result += f"{piece['number']}. "
            
            # Tipo de pieza
            type_names = {
                'panel': 'PANEL/TABLERO',
                'drawer_part': 'PIEZA DE CAJÓN',
                'leg': 'PATA'
            }
            result += type_names.get(piece['type'], piece['type'].upper())
            
            # Dimensiones
            result += "\n   Dimensiones: "
            dims = piece['dims']
            if piece['type'] == 'leg' and piece.get('shape') == 'cylindrical':
                result += f"Ø{dims[0]*100:.1f} × {dims[1]*100:.1f} cm"
            elif len(dims) == 3:
                result += f"{dims[0]*100:.1f} × {dims[1]*100:.1f} × {dims[2]*100:.1f} cm"
            else:
                result += f"{' × '.join([f'{d*100:.1f}' for d in dims])} cm"
            
            # Cantidad
            qty = len(piece['components'])
            result += f"\n   Cantidad: {qty}"
            if qty > 1:
                result += f" ({', '.join(piece['components'])})"
            else:
                result += f" ({piece['components'][0]})"
            
            # Anotaciones de despiece
            if piece['annotations']:
                result += "\n   Especificaciones:"
                for key, value in piece['annotations'].items():
                    result += f"\n     • {key.capitalize()}: {value}"
            
            result += "\n\n"
        
        # Resumen
        result += f"{'='*70}\n"
        result += f"RESUMEN\n"
        result += f"{'='*70}\n"
        result += f"Total de piezas diferentes: {len(pieces)}\n"
        total_components = sum(len(p['components']) for p in pieces.values())
        result += f"Total de componentes: {total_components}\n"
        
        if self.joins:
            result += f"Uniones detectadas: {len(self.joins)}\n"
        
        return result
    
    def generate_materials_list(self):
        """
        Genera lista de materiales agrupada
        
        Returns:
            String con la lista de materiales
        """
        if not self.components:
            return "No hay componentes para generar lista de materiales"
        
        # Recopilar materiales de las anotaciones
        materials = {}
        
        for comp in self.components:
            if comp['name'] not in self.annotations:
                continue
            
            annots = self.get_annotations(comp['name'], cutlist_only=True)
            material = annots.get('material', 'Sin especificar')
            
            if material not in materials:
                materials[material] = {
                    'components': [],
                    'area': 0,
                    'length': 0,
                    'volume': 0
                }
            
            materials[material]['components'].append(comp['name'])
            
            # Calcular áreas/volúmenes según tipo
            comp_type = comp['type']
            
            if comp_type == 'panel' or comp_type == 'drawer_part':
                area = comp['width'] * comp['depth']
                materials[material]['area'] += area
                volume = area * comp['thickness']
                materials[material]['volume'] += volume
            
            elif comp_type == 'leg':
                if comp.get('shape') == 'cylindrical':
                    length = comp['height']
                    materials[material]['length'] += length
                    # Volumen cilindro: π * r² * h
                    radius = comp['width'] / 2
                    volume = math.pi * radius**2 * comp['height']
                    materials[material]['volume'] += volume
                else:
                    # Pata rectangular
                    length = comp['height']
                    materials[material]['length'] += length
                    volume = comp['width'] * comp['depth'] * comp['height']
                    materials[material]['volume'] += volume
        
        # Generar lista
        result = f"\n{'='*70}\n"
        result += f"LISTA DE MATERIALES - {self.name.upper()}\n"
        result += f"{'='*70}\n\n"
        
        if not materials:
            result += "No hay materiales especificados en las anotaciones.\n"
            result += "Usa annotate(componente, 'material', 'nombre', cutlist=True)\n"
            return result
        
        for material, data in materials.items():
            result += f"▸ {material}\n"
            result += f"  Componentes: {len(data['components'])}\n"
            
            if data['area'] > 0:
                result += f"  Área total: {data['area']:.3f} m² ({data['area']*10000:.1f} cm²)\n"
            
            if data['length'] > 0:
                result += f"  Longitud total: {data['length']:.3f} m ({data['length']*100:.1f} cm)\n"
            
            result += f"  Volumen total: {data['volume']:.4f} m³\n"
            result += f"  Piezas: {', '.join(data['components'])}\n\n"
        
        # Totales
        total_volume = sum(d['volume'] for d in materials.values())
        result += f"{'='*70}\n"
        result += f"VOLUMEN TOTAL: {total_volume:.4f} m³\n"
        
        return result


if __name__ == "__main__":
    # Test completo Fase 3
    print("Prototipeador de Muebles v1.0 - Test Fase 3")
    print("="*60)
    
    # Crear mesa con cajón
    pm = PrototipeadorMuebles("mesa_escritorio")
    
    print("\n--- ESTRUCTURA PRINCIPAL ---")
    print(pm.add_panel(0, 0, 0.7, 1.2, 0.6, 0.025, "tapa"))
    print(pm.add_leg(0.05, 0.05, 0, 0.04, 0.04, 0.7, "pata1"))
    print(pm.copy_component("pata1", 1.11, 0.05, 0, "pata2"))
    print(pm.mirror_component("pata1", 'y', 0.3, "pata3"))
    print(pm.mirror_component("pata2", 'y', 0.3, "pata4"))
    
    print("\n--- CAJÓN ---")
    print(pm.add_drawer(0.3, 0.1, 0.4, 0.6, 0.45, 0.12, "cajon_central"))
    
    print("\n--- ANOTACIONES ---")
    print(pm.annotate("tapa", "material", "Pino finger 25mm", cutlist=True))
    print(pm.annotate("tapa", "acabado", "Aceite natural", cutlist=True))
    print(pm.annotate("tapa", "nota_cliente", "Cliente prefiere tono miel"))
    
    print(pm.annotate("pata1", "material", "Eucalipto 40×40mm", cutlist=True))
    
    print(pm.annotate("cajon_central_frente", "material", "MDF 15mm", cutlist=True))
    print(pm.annotate("cajon_central_frente", "acabado", "Lacar blanco", cutlist=True))
    print(pm.annotate("cajon_central_fondo", "material", "Terciado 6mm", cutlist=True))
    
    print("\n--- DETECCIÓN DE UNIONES ---")
    print(pm.detect_joins())
    print(pm.list_joins())
    
    print("\n--- DESPIECE ---")
    print(pm.generate_cutlist())
    
    print("\n--- LISTA DE MATERIALES ---")
    print(pm.generate_materials_list())
    
    print("\n--- GUARDAR ---")
    print(pm.save_design("test_escritorio.json"))
    
    print("\n" + "="*60)
    print("✓ Test Fase 3 Completado")
    print("="*60)
