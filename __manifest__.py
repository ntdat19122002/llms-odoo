{
    'name': "Nest Llms TXT",
    'summary': """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",
    'description': """Long description of module's purpose""",
    'author': "My Company",
    'website': "http://www.yourcompany.com",
    'category': 'Uncategorized',
    'version': '0.1',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/setting_views.xml',
        'views/views.xml',
        'views/menu_items.xml',
        'views/templates.xml',
    ],
    'assets': {
        'nestllms.llm_js_package_assets': [
            'nestllms/static/js/index.js'
        ]
    }
}
