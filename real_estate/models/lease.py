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
    created_by=fields.Many2one('res.users', string='Created By' ,readonly=True)
    duration_months = fields.Integer(string='Duration (Months)', compute='_compute_duration', store=True)
    is_active = fields.Boolean(string='Currently Active', compute='_compute_is_active')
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
        vals['created_by'] = self.env.user.id
       
        if self.env.user.has_group('real_estate.group_property_manager')or self.env.user.has_group('real_estate.group_lease_manager') :
             vals['deposit_paid'] = 20/100 *  property.price
        
        elif self.env.user.has_group('real_estate.group_agent')or self.env.user.has_group('real_estate.group_lease'):
             vals['deposit_paid'] = 10/100 *  property.price
                  
        
        vals['notes']=tenant.name,property.price,property.name,self.env.user.name
        #vals['end_date'] = fields.Date.add(fields.Date.today(), months=12)
        
        return super(Lease, self).create(vals)

    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'state': 'draft',
            'monthly_rent': 500,
        })
        return super().copy(default)
    
    @api.depends('start_date', 'end_date')
    def _compute_duration(self):
        """Calculate lease duration in months"""
        for record in self:
            if record.start_date and record.end_date:
                duration = record.end_date - record.start_date
                record.duration_months = int(duration.days / 30)
            else:
                record.duration_months = 0

    @api.depends('start_date', 'end_date', 'state')
    def _compute_is_active(self):
        """Check if lease is currently active"""
        today = fields.Date.today()
        for record in self:
            if record.state == 'active' and record.start_date and record.end_date:
                record.is_active = record.start_date <= today <= record.end_date
                
            else:
                record.is_active = False
                
                


    @api.onchange('monthly_rent')
    def _onchange_monthly_rent(self):
        """Set deposit as one month rent."""
        if self.monthly_rent and not self.deposit_paid:
            self.deposit_paid = self.monthly_rent

   
        
            


