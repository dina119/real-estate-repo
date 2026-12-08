from odoo import models, fields, api
from odoo.exceptions import AccessError

class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property'

    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    price = fields.Float(string='Monthly Rent', required=True)    
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    available = fields.Boolean(string='Available', default=True, index=True) 
    square_feet = fields.Float(string='Square Feet', required=True)
    Agent_id = fields.Many2one('res.users', string='Agent', required=True, index=True)
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)

    def mark_as_available(self):
        """Mark property as available"""
        if not self.env.user.has_group('real_estate.group_property_manager'):
            raise AccessError("Only Property Managers can mark properties as available.")
        for record in self:
            record.write({'available': True,'description': record.name,})

    def mark_as_unavailable(self):
        """Mark property as available"""
        for record in self:
            record.write({'available': False,'description': 'This property is no longer available for rent.',})

    def get_available_properties(self):
        available_properties =  self.search([('available', '=', True)])      
        print("Available Properties:", available_properties.mapped('name'))  
        for record in self:
            record.write({'description':available_properties.mapped('name') ,})



        
   
   


