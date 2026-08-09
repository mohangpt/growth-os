{
    'name': 'Quick Commerce Growth OS',
    'version': '17.0.1.0.0',
    'category': 'Marketing/Commerce',
    'summary': 'Wizard of Oz PoC for Quick Commerce Growth OS',
    'description': """
        Quick Commerce Growth OS Proof of Concept module for Odoo 17.
        Integrates darkstore management, ad campaign monitoring, bleeding ad budget detection,
        and real-time analytics dashboard powered by external FastAPI engine.
    """,
    'author': 'Antigravity AI',
    'website': 'https://github.com/growthOs',
    'depends': ['base', 'web'],
    'data': [
        'security/ir.model.access.csv',
        'views/campaign_views.xml',
        'views/menu_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'qc_growth_os/static/src/js/dashboard.js',
            'qc_growth_os/static/src/xml/dashboard.xml',
        ],
    },
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
