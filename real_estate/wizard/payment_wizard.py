from odoo import models, fields, api

class PaymentWizard(models.TransientModel):
    _name = 'payment.wizard'
    _description = 'Payment Wizard'
    
    name = fields.Char(string='Lease Reference', default='New')
    lease_id = fields.Many2one('real_estate.lease', string='Lease', required=True, ondelete='cascade',domain="[('state', '=', 'active')]")
    due_date = fields.Date(string='Due Date', required=True, tracking=True)
    amount = fields.Float(string='Amount Due', required=True, tracking=True)
    payment_date = fields.Date(string='Payment Date', tracking=True)
    payment_methods_id = fields.Many2one(
    'payment.methods',
    string='Payment Method'
)
    def action_submit_request(self):
        self.ensure_one()
        
        payment = self.env['lease.payment'].create({
            'name': self.name,
            'lease_id': self.lease_id.id,
            'due_date': self.due_date,
            'amount': self.amount,
            'payment_date': self.payment_date,
            'payment_methods_id': self.payment_methods_id.id,
        })

        return {
           'type': 'ir.actions.act_window',
           'res_model': 'lease.payment',
           'res_id': payment.id,
           'views': [(False, 'form')],
           'target': 'current',
        }

    
