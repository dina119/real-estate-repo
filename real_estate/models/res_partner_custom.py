# from pydantic import ValidationError
# from odoo.exceptions import UserError
from odoo import models, fields

class resPartner(models.Model):
    _inherit = 'res.partner'

    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True) 

    Is_Tenant=fields.Boolean(string='Is Tenant', default=False)    
    
    def toggle_active(self):
        res = super(resPartner, self).toggle_active()
        for rec in self:
            rec.write({'comment': 'restored'})
        print("name :",self.name)
        return res  


