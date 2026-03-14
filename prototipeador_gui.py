#!/usr/bin/env python3
"""
Prototipeador de Muebles GUI v1.0
Interfaz gráfica para diseño de muebles con vista 3D
"""

import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
from prototipeador_muebles import PrototipeadorMuebles
import sys

class PrototipeadorGUI:
    """Interfaz gráfica para el Prototipeador de Muebles"""
    
    def __init__(self):
        self.pm = None
        self.fig = None
        self.ax = None
        
        # Comandos y aliases
        self.comandos = {
            # Componentes
            'panel': ('add_panel', 'Agregar panel: panel <x> <y> <z> <ancho> <prof> [grosor] [nombre]'),
            'pa': ('add_panel', 'Alias de panel'),
            'pata': ('add_leg', 'Agregar pata: pata <x> <y> <z> <ancho> <prof> <alto> [nombre] [forma]'),
            'pt': ('add_leg', 'Alias de pata'),
            'cajon': ('add_drawer', 'Agregar cajón: cajon <x> <y> <z> <ancho> <prof> <alto> [nombre]'),
            'cj': ('add_drawer', 'Alias de cajón'),
            
            # Anotaciones
            'anotar': ('annotate', 'Anotar: anotar <componente> <clave> <valor> [despiece]'),
            'an': ('annotate', 'Alias de anotar'),
            
            # Medición
            'medir': ('measure', 'Medir: medir <comp1> [comp2]'),
            'md': ('measure', 'Alias de medir'),
            'medir_puntos': ('measure_points', 'Medir puntos: medir_puntos <x1> <y1> <z1> <x2> <y2> <z2>'),
            'guardar_medida': ('save_measurement', 'Guardar última medida: guardar_medida <nombre>'),
            'gm': ('save_measurement', 'Alias de guardar_medida'),
            
            # Transformaciones
            'copiar': ('copy_component', 'Copiar: copiar <comp> <x> <y> <z> <nombre>'),
            'cp': ('copy_component', 'Alias de copiar'),
            'simetrizar': ('mirror_component', 'Simetrizar: simetrizar <comp> <eje> <centro> [nombre]'),
            'sm': ('mirror_component', 'Alias de simetrizar'),
            'mover': ('move', 'Mover: mover <componente/grupo> <dx> <dy> <dz>'),
            'mv': ('move', 'Alias de mover'),
            
            # Agrupamiento
            'agrupar': ('group', 'Agrupar: agrupar <comp1> <comp2> ... nombre=<nombre>'),
            'ag': ('group', 'Alias de agrupar'),
            'desagrupar': ('ungroup', 'Desagrupar: desagrupar <grupo> [recursivo]'),
            'dg': ('ungroup', 'Alias de desagrupar'),
            
            # Documentación
            'detectar_uniones': ('detect_joins', 'Detectar uniones: detectar_uniones'),
            'du': ('detect_joins', 'Alias de detectar_uniones'),
            'despiece': ('generate_cutlist', 'Generar despiece: despiece'),
            'dp': ('generate_cutlist', 'Alias de despiece'),
            'materiales': ('generate_materials_list', 'Lista de materiales: materiales'),
            'mt': ('materiales', 'Alias de materiales'),
            
            # Utilidades
            'listar': ('list_components', 'Listar componentes: listar'),
            'ls': ('list_components', 'Alias de listar'),
            'listar_grupos': ('list_groups', 'Listar grupos: listar_grupos'),
            'lg': ('list_groups', 'Alias de listar_grupos'),
            'listar_medidas': ('list_measurements', 'Listar medidas: listar_medidas'),
            'lm': ('list_measurements', 'Alias de listar_medidas'),
            'listar_uniones': ('list_joins', 'Listar uniones: listar_uniones'),
            'lu': ('list_joins', 'Alias de listar_uniones'),
            
            # Archivos
            'nuevo': ('new_furniture', 'Nuevo mueble: nuevo [nombre]'),
            'n': ('new_furniture', 'Alias de nuevo'),
            'guardar': ('save_design', 'Guardar: guardar [archivo]'),
            'g': ('save_design', 'Alias de guardar'),
            'cargar': ('load_design', 'Cargar: cargar <archivo>'),
            'c': ('load_design', 'Alias de cargar'),
            
            # Vista
            'ver': ('refresh_view', 'Actualizar vista: ver'),
            'v': ('refresh_view', 'Alias de ver'),
            
            # Ayuda
            'ayuda': ('help', 'Mostrar ayuda: ayuda [comando]'),
            'h': ('help', 'Alias de ayuda'),
            'salir': ('exit', 'Salir: salir'),
            'q': ('exit', 'Alias de salir'),
        }
    
    def crear_ventana(self):
        """Crea la ventana principal con vista 3D"""
        self.fig = plt.figure(figsize=(14, 8))
        self.ax = self.fig.add_subplot(111, projection='3d')
        
        # Configurar callback para actualizar
        if self.pm:
            self.pm.set_update_callback(self.actualizar_vista)
        
        self.actualizar_vista()
        plt.tight_layout()
    
    def actualizar_vista(self):
        """Actualiza la vista 3D del mueble"""
        if not self.ax:
            return
        
        self.ax.clear()
        
        if not self.pm or not self.pm.components:
            self.ax.text(0, 0, 0, 'Sin componentes\nUsa: panel, pata, cajon', 
                        ha='center', va='center', fontsize=12)
            self.ax.set_xlabel('X (m)')
            self.ax.set_ylabel('Y (m)')
            self.ax.set_zlabel('Z (m)')
            self.ax.set_xlim([-0.5, 0.5])
            self.ax.set_ylim([-0.5, 0.5])
            self.ax.set_zlim([0, 1])
            plt.draw()
            return
        
        # Dibujar componentes
        for comp in self.pm.components:
            self._dibujar_componente(comp)
        
        # Configurar límites
        self._ajustar_limites()
        
        # Etiquetas
        self.ax.set_xlabel('X (m)')
        self.ax.set_ylabel('Y (m)')
        self.ax.set_zlabel('Z (m)')
        self.ax.set_title(f'Mueble: {self.pm.name}', fontsize=14, fontweight='bold')
        
        # Vista isométrica
        self.ax.view_init(elev=25, azim=45)
        
        plt.draw()
    
    def _dibujar_componente(self, comp):
        """Dibuja un componente en 3D"""
        comp_type = comp['type']
        
        # Colores por tipo
        colores = {
            'panel': 'saddlebrown',
            'leg': 'peru',
            'drawer_part': 'burlywood'
        }
        color = colores.get(comp_type, 'gray')
        
        # Obtener vértices según tipo
        if comp_type in ['panel', 'drawer_part']:
            vertices = self._get_panel_vertices(comp)
        elif comp_type == 'leg':
            if comp.get('shape') == 'cylindrical':
                self._dibujar_cilindro(comp)
                return
            else:
                vertices = self._get_leg_vertices(comp)
        else:
            return
        
        # Crear caras
        faces = [
            [vertices[0], vertices[1], vertices[2], vertices[3]],  # Inferior
            [vertices[4], vertices[5], vertices[6], vertices[7]],  # Superior
            [vertices[0], vertices[1], vertices[5], vertices[4]],  # Frente
            [vertices[2], vertices[3], vertices[7], vertices[6]],  # Atrás
            [vertices[0], vertices[3], vertices[7], vertices[4]],  # Izquierda
            [vertices[1], vertices[2], vertices[6], vertices[5]],  # Derecha
        ]
        
        # Dibujar
        poly = Poly3DCollection(faces, alpha=0.7, facecolor=color, edgecolor='black', linewidth=0.5)
        self.ax.add_collection3d(poly)
        
        # Etiqueta en el centro
        cx = comp['x'] + comp['width'] / 2
        cy = comp['y'] + comp['depth'] / 2
        if comp_type in ['panel', 'drawer_part']:
            cz = comp['z'] + comp['thickness'] / 2
        else:
            cz = comp['z'] + comp['height'] / 2
        
        self.ax.text(cx, cy, cz, comp['name'], fontsize=8, ha='center')
    
    def _get_panel_vertices(self, comp):
        """Obtiene vértices de un panel"""
        x, y, z = comp['x'], comp['y'], comp['z']
        w, d, t = comp['width'], comp['depth'], comp['thickness']
        
        return [
            [x, y, z], [x+w, y, z], [x+w, y+d, z], [x, y+d, z],  # Inferior
            [x, y, z+t], [x+w, y, z+t], [x+w, y+d, z+t], [x, y+d, z+t]  # Superior
        ]
    
    def _get_leg_vertices(self, comp):
        """Obtiene vértices de una pata rectangular"""
        x, y, z = comp['x'], comp['y'], comp['z']
        w, d, h = comp['width'], comp['depth'], comp['height']
        
        return [
            [x, y, z], [x+w, y, z], [x+w, y+d, z], [x, y+d, z],  # Inferior
            [x, y, z+h], [x+w, y, z+h], [x+w, y+d, z+h], [x, y+d, z+h]  # Superior
        ]
    
    def _dibujar_cilindro(self, comp):
        """Dibuja una pata cilíndrica"""
        x, y, z = comp['x'], comp['y'], comp['z']
        radius = comp['width'] / 2
        height = comp['height']
        
        # Crear cilindro
        theta = np.linspace(0, 2*np.pi, 20)
        z_cyl = np.array([z, z + height])
        theta_grid, z_grid = np.meshgrid(theta, z_cyl)
        
        x_cyl = x + radius + radius * np.cos(theta_grid)
        y_cyl = y + radius + radius * np.sin(theta_grid)
        
        self.ax.plot_surface(x_cyl, y_cyl, z_grid, alpha=0.7, color='peru', edgecolor='black', linewidth=0.5)
        
        # Etiqueta
        cx = x + radius
        cy = y + radius
        cz = z + height / 2
        self.ax.text(cx, cy, cz, comp['name'], fontsize=8, ha='center')
    
    def _ajustar_limites(self):
        """Ajusta los límites de la vista según los componentes"""
        if not self.pm or not self.pm.components:
            return
        
        # Encontrar bounds de todos los componentes
        min_x = min_y = min_z = float('inf')
        max_x = max_y = max_z = float('-inf')
        
        for comp in self.pm.components:
            bounds = self.pm._get_component_bounds(comp)
            if bounds:
                min_x = min(min_x, bounds['min'][0])
                min_y = min(min_y, bounds['min'][1])
                min_z = min(min_z, bounds['min'][2])
                max_x = max(max_x, bounds['max'][0])
                max_y = max(max_y, bounds['max'][1])
                max_z = max(max_z, bounds['max'][2])
        
        # Agregar margen
        margen = 0.2
        self.ax.set_xlim([min_x - margen, max_x + margen])
        self.ax.set_ylim([min_y - margen, max_y + margen])
        self.ax.set_zlim([min_z - margen, max_z + margen])
        
        # Aspecto igual
        max_range = max(max_x - min_x, max_y - min_y, max_z - min_z)
        mid_x = (max_x + min_x) / 2
        mid_y = (max_y + min_y) / 2
        mid_z = (max_z + min_z) / 2
        
        self.ax.set_xlim([mid_x - max_range/2, mid_x + max_range/2])
        self.ax.set_ylim([mid_y - max_range/2, mid_y + max_range/2])
        self.ax.set_zlim([mid_z - max_range/2, mid_z + max_range/2])
    
    def procesar_comando(self, linea):
        """Procesa un comando ingresado"""
        if not linea.strip():
            return
        
        partes = linea.strip().split()
        cmd = partes[0].lower()
        args = partes[1:]
        
        # Verificar si es un comando conocido
        if cmd not in self.comandos:
            print(f"❌ Comando desconocido: {cmd}")
            print("   Usa 'ayuda' para ver comandos disponibles")
            return
        
        metodo_name, _ = self.comandos[cmd]
        
        # Ejecutar comando
        try:
            if metodo_name == 'new_furniture':
                self._cmd_nuevo(args)
            elif metodo_name == 'add_panel':
                self._cmd_panel(args)
            elif metodo_name == 'add_leg':
                self._cmd_pata(args)
            elif metodo_name == 'add_drawer':
                self._cmd_cajon(args)
            elif metodo_name == 'annotate':
                self._cmd_anotar(args)
            elif metodo_name == 'measure':
                self._cmd_medir(args)
            elif metodo_name == 'measure_points':
                self._cmd_medir_puntos(args)
            elif metodo_name == 'save_measurement':
                self._cmd_guardar_medida(args)
            elif metodo_name == 'copy_component':
                self._cmd_copiar(args)
            elif metodo_name == 'mirror_component':
                self._cmd_simetrizar(args)
            elif metodo_name == 'move':
                self._cmd_mover(args)
            elif metodo_name == 'group':
                self._cmd_agrupar(args)
            elif metodo_name == 'ungroup':
                self._cmd_desagrupar(args)
            elif metodo_name == 'detect_joins':
                self._cmd_detectar_uniones(args)
            elif metodo_name == 'generate_cutlist':
                self._cmd_despiece(args)
            elif metodo_name == 'generate_materials_list':
                self._cmd_materiales(args)
            elif metodo_name == 'list_components':
                self._cmd_listar(args)
            elif metodo_name == 'list_groups':
                self._cmd_listar_grupos(args)
            elif metodo_name == 'list_measurements':
                self._cmd_listar_medidas(args)
            elif metodo_name == 'list_joins':
                self._cmd_listar_uniones(args)
            elif metodo_name == 'save_design':
                self._cmd_guardar(args)
            elif metodo_name == 'load_design':
                self._cmd_cargar(args)
            elif metodo_name == 'refresh_view':
                self.actualizar_vista()
                print("✓ Vista actualizada")
            elif metodo_name == 'help':
                self._cmd_ayuda(args)
            elif metodo_name == 'exit':
                self._cmd_salir(args)
            else:
                print(f"❌ Comando no implementado: {metodo_name}")
        
        except Exception as e:
            print(f"❌ Error: {str(e)}")
    
    # ==================== COMANDOS ====================
    
    def _verificar_mueble(self):
        """Verifica que haya un mueble activo"""
        if not self.pm:
            print("❌ No hay mueble activo. Usa 'nuevo' primero.")
            return False
        return True
    
    def _cmd_nuevo(self, args):
        """Crear nuevo mueble"""
        nombre = args[0] if args else "mueble"
        self.pm = PrototipeadorMuebles(nombre)
        self.pm.set_update_callback(self.actualizar_vista)
        print(f"✓ Nuevo mueble: {nombre}")
        self.actualizar_vista()
    
    def _cmd_panel(self, args):
        """Agregar panel"""
        if not self._verificar_mueble():
            return
        
        if len(args) < 5:
            print("❌ Faltan parámetros: panel <x> <y> <z> <ancho> <prof> [grosor] [nombre]")
            return
        
        x, y, z = float(args[0]), float(args[1]), float(args[2])
        width, depth = float(args[3]), float(args[4])
        thickness = float(args[5]) if len(args) > 5 and self._is_number(args[5]) else None
        name = args[6] if len(args) > 6 else (args[5] if len(args) > 5 and not self._is_number(args[5]) else "panel")
        
        print(self.pm.add_panel(x, y, z, width, depth, thickness, name))
    
    def _cmd_pata(self, args):
        """Agregar pata"""
        if not self._verificar_mueble():
            return
        
        if len(args) < 6:
            print("❌ Faltan parámetros: pata <x> <y> <z> <ancho> <prof> <alto> [nombre] [forma]")
            return
        
        x, y, z = float(args[0]), float(args[1]), float(args[2])
        width, depth, height = float(args[3]), float(args[4]), float(args[5])
        name = args[6] if len(args) > 6 and not self._is_number(args[6]) else "pata"
        shape = args[7] if len(args) > 7 else ('rectangular' if len(args) <= 6 else (args[6] if args[6] in ['rectangular', 'cylindrical'] else 'rectangular'))
        
        print(self.pm.add_leg(x, y, z, width, depth, height, name, shape))
    
    def _cmd_cajon(self, args):
        """Agregar cajón"""
        if not self._verificar_mueble():
            return
        
        if len(args) < 6:
            print("❌ Faltan parámetros: cajon <x> <y> <z> <ancho> <prof> <alto> [nombre]")
            return
        
        x, y, z = float(args[0]), float(args[1]), float(args[2])
        width, depth, height = float(args[3]), float(args[4]), float(args[5])
        name = args[6] if len(args) > 6 else "cajon"
        
        print(self.pm.add_drawer(x, y, z, width, depth, height, name))
    
    def _cmd_anotar(self, args):
        """Anotar componente"""
        if not self._verificar_mueble():
            return
        
        if len(args) < 3:
            print("❌ Faltan parámetros: anotar <componente> <clave> <valor> [despiece]")
            return
        
        comp = args[0]
        key = args[1]
        # Unir todos los args restantes excepto si el último es "despiece"
        cutlist = args[-1].lower() == 'despiece'
        if cutlist:
            value = ' '.join(args[2:-1])
        else:
            value = ' '.join(args[2:])
        
        print(self.pm.annotate(comp, key, value, cutlist))
    
    def _cmd_medir(self, args):
        """Medir entre componentes"""
        if not self._verificar_mueble():
            return
        
        if len(args) < 1:
            print("❌ Faltan parámetros: medir <comp1> [comp2]")
            return
        
        comp1 = args[0]
        comp2 = args[1] if len(args) > 1 else None
        
        result = self.pm.measure(comp1, comp2)
        if isinstance(result, tuple):
            dist, dx, dy, dz = result
            if comp2:
                print(f"Distancia {comp1} → {comp2}: {dist:.3f}m ({dist*100:.1f}cm)")
            else:
                print(f"Distancia {comp1} → origen: {dist:.3f}m ({dist*100:.1f}cm)")
            print(f"  Δx: {dx:.3f}m, Δy: {dy:.3f}m, Δz: {dz:.3f}m")
            
            # Preguntar si guardar
            respuesta = input("¿Guardar medida? (nombre o Enter para no): ").strip()
            if respuesta:
                print(self.pm.save_last_measurement(respuesta))
        else:
            print(result)
    
    def _cmd_medir_puntos(self, args):
        """Medir entre puntos"""
        if not self._verificar_mueble():
            return
        
        if len(args) < 6:
            print("❌ Faltan parámetros: medir_puntos <x1> <y1> <z1> <x2> <y2> <z2>")
            return
        
        x1, y1, z1 = float(args[0]), float(args[1]), float(args[2])
        x2, y2, z2 = float(args[3]), float(args[4]), float(args[5])
        
        dist, dx, dy, dz = self.pm.measure_points(x1, y1, z1, x2, y2, z2)
        print(f"Distancia: {dist:.3f}m ({dist*100:.1f}cm)")
        print(f"  Δx: {dx:.3f}m, Δy: {dy:.3f}m, Δz: {dz:.3f}m")
        
        respuesta = input("¿Guardar medida? (nombre o Enter para no): ").strip()
        if respuesta:
            print(self.pm.save_last_measurement(respuesta))
    
    def _cmd_guardar_medida(self, args):
        """Guardar última medida"""
        if not self._verificar_mueble():
            return
        
        if len(args) < 1:
            print("❌ Falta nombre: guardar_medida <nombre>")
            return
        
        print(self.pm.save_last_measurement(args[0]))
    
    def _cmd_copiar(self, args):
        """Copiar componente"""
        if not self._verificar_mueble():
            return
        
        if len(args) < 5:
            print("❌ Faltan parámetros: copiar <comp> <x> <y> <z> <nombre>")
            return
        
        comp = args[0]
        x, y, z = float(args[1]), float(args[2]), float(args[3])
        nombre = args[4]
        
        print(self.pm.copy_component(comp, x, y, z, nombre))
    
    def _cmd_simetrizar(self, args):
        """Simetrizar componente"""
        if not self._verificar_mueble():
            return
        
        if len(args) < 3:
            print("❌ Faltan parámetros: simetrizar <comp> <eje> <centro> [nombre]")
            return
        
        comp = args[0]
        eje = args[1].lower()
        centro = float(args[2])
        nombre = args[3] if len(args) > 3 else None
        
        print(self.pm.mirror_component(comp, eje, centro, nombre))
    
    def _cmd_mover(self, args):
        """Mover componente o grupo"""
        if not self._verificar_mueble():
            return
        
        if len(args) < 4:
            print("❌ Faltan parámetros: mover <componente/grupo> <dx> <dy> <dz>")
            return
        
        target = args[0]
        dx, dy, dz = float(args[1]), float(args[2]), float(args[3])
        
        print(self.pm.move(target, dx, dy, dz))
    
    def _cmd_agrupar(self, args):
        """Agrupar componentes"""
        if not self._verificar_mueble():
            return
        
        if len(args) < 2:
            print("❌ Faltan parámetros: agrupar <comp1> <comp2> ... nombre=<nombre>")
            return
        
        # Buscar nombre=...
        nombre = None
        componentes = []
        for arg in args:
            if arg.startswith('nombre='):
                nombre = arg.split('=')[1]
            else:
                componentes.append(arg)
        
        if not nombre:
            print("❌ Falta nombre del grupo: nombre=<nombre>")
            return
        
        print(self.pm.group(*componentes, name=nombre))
    
    def _cmd_desagrupar(self, args):
        """Desagrupar grupo"""
        if not self._verificar_mueble():
            return
        
        if len(args) < 1:
            print("❌ Falta parámetro: desagrupar <grupo> [recursivo]")
            return
        
        grupo = args[0]
        recursivo = len(args) > 1 and args[1].lower() == 'recursivo'
        
        print(self.pm.ungroup(grupo, recursivo))
    
    def _cmd_detectar_uniones(self, args):
        """Detectar uniones"""
        if not self._verificar_mueble():
            return
        
        print(self.pm.detect_joins())
    
    def _cmd_despiece(self, args):
        """Generar despiece"""
        if not self._verificar_mueble():
            return
        
        print(self.pm.generate_cutlist())
    
    def _cmd_materiales(self, args):
        """Lista de materiales"""
        if not self._verificar_mueble():
            return
        
        print(self.pm.generate_materials_list())
    
    def _cmd_listar(self, args):
        """Listar componentes"""
        if not self._verificar_mueble():
            return
        
        print(self.pm.list_components())
    
    def _cmd_listar_grupos(self, args):
        """Listar grupos"""
        if not self._verificar_mueble():
            return
        
        print(self.pm.list_groups())
    
    def _cmd_listar_medidas(self, args):
        """Listar medidas"""
        if not self._verificar_mueble():
            return
        
        print(self.pm.list_measurements())
    
    def _cmd_listar_uniones(self, args):
        """Listar uniones"""
        if not self._verificar_mueble():
            return
        
        print(self.pm.list_joins())
    
    def _cmd_guardar(self, args):
        """Guardar diseño"""
        if not self._verificar_mueble():
            return
        
        archivo = args[0] if args else f"{self.pm.name}.json"
        print(self.pm.save_design(archivo))
    
    def _cmd_cargar(self, args):
        """Cargar diseño"""
        if len(args) < 1:
            print("❌ Falta archivo: cargar <archivo>")
            return
        
        if not self.pm:
            self.pm = PrototipeadorMuebles()
            self.pm.set_update_callback(self.actualizar_vista)
        
        print(self.pm.load_design(args[0]))
    
    def _cmd_ayuda(self, args):
        """Mostrar ayuda"""
        if args:
            # Ayuda de comando específico
            cmd = args[0].lower()
            if cmd in self.comandos:
                _, desc = self.comandos[cmd]
                print(f"\n{desc}\n")
            else:
                print(f"❌ Comando desconocido: {cmd}")
        else:
            # Ayuda general
            print("\n" + "="*70)
            print("PROTOTIPEADOR DE MUEBLES - COMANDOS")
            print("="*70)
            
            categorias = {
                'Componentes': ['panel', 'pata', 'cajon'],
                'Anotaciones': ['anotar'],
                'Medición': ['medir', 'medir_puntos', 'guardar_medida', 'listar_medidas'],
                'Transformaciones': ['copiar', 'simetrizar', 'mover'],
                'Agrupamiento': ['agrupar', 'desagrupar', 'listar_grupos'],
                'Documentación': ['detectar_uniones', 'despiece', 'materiales', 'listar_uniones'],
                'Archivos': ['nuevo', 'guardar', 'cargar'],
                'Utilidades': ['listar', 'ver', 'ayuda', 'salir']
            }
            
            for categoria, cmds in categorias.items():
                print(f"\n{categoria}:")
                for cmd in cmds:
                    if cmd in self.comandos:
                        _, desc = self.comandos[cmd]
                        print(f"  {desc}")
            
            print("\n" + "="*70)
            print("Usa 'ayuda <comando>' para detalles de un comando específico")
            print("="*70 + "\n")
    
    def _cmd_salir(self, args):
        """Salir del programa"""
        print("¡Hasta luego!")
        plt.close('all')
        sys.exit(0)
    
    def _is_number(self, s):
        """Verifica si un string es número"""
        try:
            float(s)
            return True
        except ValueError:
            return False
    
    def run(self):
        """Ejecuta la interfaz"""
        print("\n" + "="*70)
        print("🪑 PROTOTIPEADOR DE MUEBLES v1.0")
        print("="*70)
        print("\nComandos rápidos:")
        print("  nuevo [nombre]          - Crear mueble nuevo")
        print("  panel <x> <y> <z> ...   - Agregar panel")
        print("  pata <x> <y> <z> ...    - Agregar pata")
        print("  cajon <x> <y> <z> ...   - Agregar cajón")
        print("  ayuda                   - Ver todos los comandos")
        print("  salir                   - Cerrar programa")
        print("\n" + "="*70 + "\n")
        
        # Crear ventana
        self.crear_ventana()
        
        # Modo no bloqueante
        plt.ion()
        plt.show()
        
        # Loop de comandos
        while True:
            try:
                linea = input(">>> ")
                self.procesar_comando(linea)
            except KeyboardInterrupt:
                print("\nUsa 'salir' para cerrar")
            except EOFError:
                break


if __name__ == "__main__":
    gui = PrototipeadorGUI()
    gui.run()
