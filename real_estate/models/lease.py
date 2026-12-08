from odoo import models, fields, api
from odoo.exceptions import UserError
class Lease(models.Model):
    _name = 'real_estate.lease'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Property Lease Agreement'
    
    name = fields.Char(string='Lease Reference', required=True, readonly=True, default='New')
    property_id = fields.Many2one(
        'real_estate.property',
        string='Property',
        required=True,
        ondelete='cascade',  # If property deleted, delete lease too
        index=True
    )
    tenant_id = fields.Many2one(
        'real_estate.tenant',
        string='Tenant',
        required=True,
        ondelete='cascade',
        index=True
    )
    start_date = fields.Date(string='Start Date' ,tracking=True, default=fields.Date.today,active =True)
    end_date = fields.Date(string='End Date')
    monthly_rent = fields.Float(string='Monthly Rent', required=True)
    deposit_paid = fields.Float(string='Deposit Paid')

    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True)

    notes = fields.Text(string='Notes')

    def get_tenant_name(self):
        for lease in self:
                lease.notes=lease.tenant_id.name

    def MarkAsDraft(self):
        for lease in self:
            lease.state = 'draft'

    def MarkAsActive(self):
        for lease in self:
            lease.state = 'active'
        
    def MarkAsAtRisk(self):
            for lease in self:
                 self.state = 'at_risk'

    def MarkAsExpired(self):
        for lease in self:
            lease.state = 'expired'

    def MarkAsCancelled(self):
        for lease in self:
            lease.state = 'cancelled'

    @api.model
    def create(self, vals):
        """Override create to generate lease reference"""
        
        property = self.env['real_estate.property'].browse(vals['property_id'])
        tenant=self.env['real_estate.tenant'].browse(vals['tenant_id'])

        vals['name'] = self.env['ir.sequence'].next_by_code('real_estate.lease')
        vals['start_date'] = fields.Date.today()
        vals['monthly_rent'] = property.price

        if self.env.user.has_group('real_estate.group_property_manager'):
             vals['deposit_paid'] = 20/100 *  property.price
        
        elif self.env.user.has_group('real_estate.group_agent'):
             vals['deposit_paid'] = 10/100 *  property.price
                  
        
        vals['notes']=tenant.name,property.price,property.name
        vals['end_date'] = fields.Date.add(fields.Date.today(), months=12)
        
        return super(Lease, self).create(vals)

    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'state': 'draft',
            'monthly_rent': 500,
        })
        return super().copy(default)
        
            


