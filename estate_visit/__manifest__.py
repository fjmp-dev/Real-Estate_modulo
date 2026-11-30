{
    'name': 'Real Estate Visits',
    'summary': 'Schedule and track property visits with a calendar',
    'author': 'Francisco Javier Martinez Pena',
    'depends': ['estate'],
    'license': 'LGPL-3',
    'data': [
        'security/ir.model.access.csv',
        'views/estate_property_visit_views.xml',
        'views/estate_property_views.xml',
        'views/estate_visit_menus.xml',
    ],
    'demo': [
        'data/estate_visit_demo.xml',
    ],
}
