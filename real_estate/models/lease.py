from odoo.exceptions import ValidationError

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
    payments_ids= fields.One2many('lease.payment', 'lease_id', string='Payments')
    total_amount = fields.Float(string='Total Amount', compute='_compute_total_amount')
    total_maintenance_amount=fields.Float(string='Total Maintenance Amount', compute='_compute_total_maintenance')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
    maintenance_ids= fields.One2many('maintenance.request', 'lease_id', string='Maintenance Requests')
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
    next_payment_date = fields.Date(string='Last Reminder Sent')
    last_reminder_sent = fields.Date(string='Last Reminder Sent', readonly=True)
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
        """Override create to generate maintenance request reference"""
     
        vals['name'] = self.env['ir.sequence'].next_by_code('real_estate.maintenance_request')
        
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

    @api.depends('payments_ids','payments_ids.amount')
    def _compute_total_amount(self):
         for lease in self:
             lease.total_amount = sum(lease.payments_ids.mapped('amount'))     

    @api.depends('maintenance_ids.actual_cost')
    def _compute_total_maintenance(self):
        for lease in self:
            lease.total_maintenance_amount = sum(lease.maintenance_ids.mapped('actual_cost'))  
        
    def send_reminder_email(self):
        template_xml_id = 'real_estate.email_template_payment_upcoming'
        if not template_xml_id:
            return
            
        template = self.env.ref(template_xml_id, raise_if_not_found=False)
        if not template:
            return

        for lease in self:
            if not lease.tenant_id.email:
                lease.message_post(body="Could not send reminder: Tenant has no email.")
                continue
            template.send_mail(lease.id, force_send=True)
            lease.last_reminder_sent = fields.Date.today()

    def _cron_auto_expire_leases(self):
        """Scheduled action - expire leases whose end date has passed"""
        today = fields.Date.today()
        expired_leases = self.search([
            ('end_date', '<', today),
        ])
        for lease in expired_leases:
            lease.write({'state': 'expired'})

    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        """Ensure end date is after start date"""
        for record in self:
            if record.start_date and record.end_date:
                if record.end_date <= record.start_date:
                    raise ValidationError("End date must be after start date")

    def action_print_lease_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_report_lease_summary').report_action(self)



