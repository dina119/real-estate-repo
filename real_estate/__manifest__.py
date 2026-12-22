# -*- coding: utf-8 -*-
{
    'name': "real_estate",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','crm','mail','website','portal','base_automation'],

    # always loaded
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/data.xml',
        'data/website_menu_data.xml',
        'data/mail_template_data.xml',
        'data/lease_automation.xml',
        'views/views.xml',
        'views/templates.xml',
        'views/property_views.xml',
        'views/property_templates.xml',
        'views/tenant_templates.xml',
        'views/lease_portal_templates.xml',
        'views/maintenance_portal_templates.xml',
        'views/payment_portal_templates.xml',
        'views/payment.xml',
        'views/crm_lead_view.xml',
        'views/tenant_views.xml',
        'wizard/maintenance_request_wizard.xml',
        'wizard/payment_wizard.xml',
        'wizard/lease_bulk_wizard.xml',
        'report/property_report_template.xml',
        'report/tenant_report_template.xml',
        'report/lease_report_template.xml',
        'report/invoice_report.xml',
        'report/report.xml',
        'views/lease_view.xml',
        'views/maintenance.xml',
        'views/property_templates.xml',
        'views/res_partner.xml',
        'views/menu.xml',
        
        
    ],

    'external_dependencies': {
        'python': ['xlsxwriter'],  # or 'openpyxl'
    }, 
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}

