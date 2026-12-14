from odoo import models, fields, api
from odoo.exceptions import AccessError , ValidationError

class MaintenanceRequest(models.Model):
    _name = 'maintenance.request'
    _description = 'Property Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char(readonly=True, default='New')
    property_id = fields.Many2one(related='lease_id.property_id', store=True)
    lease_id = fields.Many2one('real_estate.lease',domain="[('state', '=', 'active')]")
    tenant_id = fields.Many2one(related='lease_id.tenant_id', store=True)
    
    issue_type = fields.Selection([
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('air_condition', 'Air Condition'),
        ('appliance', 'Appliance'),
        ('other', 'Other')
    ], required=True)
    description = fields.Text(required=True, tracking=True)
    urgency = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('emergency', 'Emergency')
    ], default='medium', required=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled')
    ], default='draft', tracking=True)
    
    assigned_to = fields.Many2one('res.users', string='Assigned To')
    scheduled_date = fields.Date()
    completion_date = fields.Date()
    actual_cost = fields.Float()
    preferred_date = fields.Date(string='Preferred Maintenance Date')
    tenant_phone = fields.Char(string='Tenant Contact Phone')
    total_cost = fields.Float(compute='_compute_total_cost', string='Total Cost')

    @api.depends('actual_cost')
    def _compute_total_cost(self):
        for record in self:
            record.total_cost = 1.3*record.actual_cost 

    # @api.onchange('scheduled_date')
    # def _validate_scheduled_date(self):
    #     for record in self:
    #         if  record.scheduled_date < fields.Date.today():
    #             raise ValidationError("Scheduled date cannot be in the past.")

    # def write(self, vals):
    #     if 'scheduled_date' in vals:
    #         if vals['scheduled_date'] < fields.Date.today():
    #             raise ValidationError("Scheduled date cannot be in the past.")
    #     return super(MaintenanceRequest, self).write(vals)

    # def create(self, vals):
    #     if 'scheduled_date' in vals:
    #         if vals['scheduled_date'] < fields.Date.today():
    #             raise ValidationError("Scheduled date cannot be in the past.")
    #     return super(MaintenanceRequest, self).create(vals)

    @api.model
    def create(self, vals):
        """Override create to generate lease reference"""
    

        vals['name'] = self.env['ir.sequence'].next_by_code('real_estate.maintenance_request')
        
        
        return super(MaintenanceRequest, self).create(vals)



