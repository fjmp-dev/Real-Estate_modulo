{
    'name': 'Real Estate',
    'author': 'Francisco Javier Martinez Pena',
    'depends': ['base', 'mail'],
    'application': True,
    'license': 'LGPL-3',
    'data': [
        'security/ir.model.access.csv',
        'views/estate_property_views.xml',
        'views/estate_property_offer_views.xml',
        'views/estate_property_type_views.xml',
        'views/estate_property_tag_views.xml',
        'views/res_users_views.xml',
        'views/estate_menus.xml',
    ],
    'demo': [
        'data/estate_demo.xml',
    ],
}
