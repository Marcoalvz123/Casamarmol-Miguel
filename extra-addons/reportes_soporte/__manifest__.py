{
    'name': 'Reportes de Soporte',
    'version': '17.0.1.0.1',
    'summary': 'Módulo de tickets de soporte y mesa de ayuda',
    'category': 'Services/Helpdesk',
    'author': 'Tu Nombre',
    'depends': ['base', 'mail', 'hr', 'sales_team'],
    'data': [
        'security/support_ticket_security.xml',
        'security/ir.model.access.csv',
        'data/hr_department_data.xml',
        'data/support_category_data.xml',
        'data/support_location_data.xml',
        'data/support_location_sequence.xml',
        'data/support_ticket_sequence.xml',
        'data/support_ticket_cron.xml',
        
        # 1. WIZARDS PRIMERO
        'wizard/close_wizard.xml',
        'wizard/support_solution_wizard.xml',
        'wizard/support_ticket_quick_filter.xml',
        'wizard/support_dashboard_wizard.xml',
        'wizard/support_ticket_reopen_wizard.xml',
        
        # 2. VISTAS DESPUÉS
        'views/support_ticket_views.xml',
        'views/support_ticket_kanban.xml',
        'views/support_ticket_metrics.xml',
        'views/support_technician_delay_views.xml',
        'views/res_users_views.xml',  # <-- ASEGÚRATE DE QUE ESTÉ AQUÍ
    ],
    'assets': {
        'web.assets_backend': [
            'reportes_soporte/static/src/js/dashboard.js',
            'reportes_soporte/static/src/xml/dashboard_template.xml',
        ],
    },
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}