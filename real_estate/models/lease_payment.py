
from odoo import models, fields, api
from odoo.exceptions import AccessError

class LeasePayment(models.Model):
    _name = 'lease.payment'
    _description = 'Lease Payment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'due_date desc, id desc'
    
    name = fields.Char(string='Lease Reference',readonly=True, default='New')
    lease_id = fields.Many2one('real_estate.lease', string='Lease', required=True, ondelete='cascade',domain="[('state', '=', 'active')]")
    due_date = fields.Date(string='Due Date', required=True, tracking=True)
    amount = fields.Float(string='Amount Due', required=True, tracking=True)
    payment_date = fields.Date(string='Payment Date', tracking=True)
    payment_methods_id = fields.Many2one(
    'payment.methods',
    string='Payment Method'
)


    @api.model
    def create(self, vals):
        """Override create to generate payment reference"""

        vals['name'] = self.env['ir.sequence'].next_by_code('real_estate.lease_payment')
        return super(LeasePayment, self).create(vals)
   
    
