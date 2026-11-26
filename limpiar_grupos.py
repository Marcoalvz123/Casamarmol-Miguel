# limpiar_grupos.py
print("--- INICIANDO LIMPIEZA DE GRUPOS DUPLICADOS ---")

# Nombres de los grupos a buscar
grupos_a_limpiar = ['Usuario de Soporte', 'Técnico de Soporte', 'Responsable de Soporte']

for nombre in grupos_a_limpiar:
    # Buscamos todos los grupos que se llamen igual
    grupos = env['res.groups'].search([('name', '=', nombre)])
    
    if len(grupos) > 1:
        print(f"⚠️ Encontrados {len(grupos)} grupos con el nombre '{nombre}'")
        
        # El grupo bueno es el que tiene un ID externo que empieza con 'reportes_soporte'
        grupo_bueno = None
        grupos_malos = env['res.groups']
        
        for g in grupos:
            xml_id = env['ir.model.data'].search([('model', '=', 'res.groups'), ('res_id', '=', g.id)], limit=1)
            if xml_id and 'reportes_soporte' in xml_id.module:
                grupo_bueno = g
            else:
                grupos_malos += g
                
        if grupo_bueno and grupos_malos:
            print(f"   -> Conservando: {grupo_bueno.name} (ID: {grupo_bueno.id})")
            for gm in grupos_malos:
                print(f"   -> Eliminando grupo fantasma (ID: {gm.id})...")
                # 1. Quitar usuarios del grupo malo
                gm.write({'users': [(5, 0, 0)]})
                # 2. Eliminar reglas de registro (ir.rule) vinculadas
                rules = env['ir.rule'].search([('groups', 'in', gm.id)])
                rules.unlink()
                # 3. Eliminar permisos de acceso (ir.model.access) vinculados
                access = env['ir.model.access'].search([('group_id', '=', gm.id)])
                access.unlink()
                # 4. Finalmente, borrar el grupo
                gm.unlink()
                print("      ✅ Eliminado.")
        else:
            print("   -> No se pudo determinar cuál era el bueno o el malo. Revisión manual necesaria.")
    else:
        print(f"✅ El grupo '{nombre}' está correcto (solo hay uno).")

print("--- LIMPIEZA TERMINADA ---")