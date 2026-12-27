from multiprocessing import context
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError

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
    square_feet = fields.Float(string='Square Feet')
    Agent_id = fields.Many2one('res.users', string='Agent', index=True)
    lease_ids = fields.One2many('real_estate.lease', 'property_id', string='Leases')   
    # invoice_count = fields.Integer(string="Invoice Count", compute='_get_invoiced')
    lease_count=fields.Integer(string="Lease Count", compute='_get_leases') 
    image_1920 = fields.Image(string="Property Image", max_width=1920, max_height=1920)
    created_date=fields.Datetime(string="Created Date", default=fields.Datetime.now, readonly=True)
    bathrooms=fields.Integer(string='Bathrooms', required=True)
    available_from=fields.Datetime()
    deposit_required=fields.Float(string='Deposit Required')
    external_id=fields.Char(string='External ID')
    created_from_api=fields.Boolean(string='Created from API', default=False)
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
    monthly_revenue = fields.Float(
        string="Monthly Revenue",
        compute='_compute_monthly_revenue'
    )
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)

    def mark_as_available(self):
        """Mark property as available"""
        # if not self.env.user.has_group('real_estate.group_property_manager'):
        #     raise AccessError("Only Property Managers can mark properties as available.")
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

    @api.depends('lease_ids.state', 'lease_ids.monthly_rent')
    def _compute_monthly_revenue(self):
        for record in self:
            # This filters and sums - reads related records
            active_leases = record.lease_ids.filtered(
                lambda l: l.state != 'expired' and l.state != 'cancelled'
            )
            record.monthly_revenue = sum(active_leases.mapped('monthly_rent'))


    # @api.depends('order_line.invoice_lines')
    # def _get_invoiced(self):
    #     # The invoice_ids are obtained thanks to the invoice lines of the SO
    #     # lines, and we also search for possible refunds created directly from
    #     # existing invoices. This is necessary since such a refund is not
    #     # directly linked to the SO.
    #     for order in self:
    #         invoices = order.order_line.invoice_lines.move_id.filtered(lambda r: r.move_type in ('out_invoice', 'out_refund'))
    #         order.invoice_ids = invoices
    #         order.invoice_count = len(invoices)
    # get all lease for this property
    
    @api.depends('lease_ids')
    def _get_leases(self):
        for property  in self:
            property.lease_count=len(property.lease_ids)


    # def action_view_invoice(self, invoices=False):
    #     if not invoices:
    #         invoices = self.mapped('invoice_ids')
    #     action = self.env['ir.actions.actions']._for_xml_id('account.action_move_out_invoice_type')
    #     if len(invoices) > 1:
    #         action['domain'] = [('id', 'in', invoices.ids)]
    #     elif len(invoices) == 1:
    #         form_view = [(self.env.ref('account.view_move_form').id, 'form')]
    #         if 'views' in action:
    #             action['views'] = form_view + [(state,view) for state,view in action['views'] if view != 'form']
    #         else:
    #             action['views'] = form_view
    #         action['res_id'] = invoices.id
    #     else:
    #         action = {'type': 'ir.actions.act_window_close'}

    #     context = {
    #         'default_move_type': 'out_invoice',
    #     }
    #     if len(self) == 1:
    #         context.update({
    #             'default_partner_id': self.partner_id.id,
    #             'default_partner_shipping_id': self.partner_shipping_id.id,
    #             'default_invoice_payment_term_id': self.payment_term_id.id or self.partner_id.property_payment_term_id.id or self.env['account.move'].default_get(['invoice_payment_term_id']).get('invoice_payment_term_id'),
    #         })
    #     action['context'] = context
    #     return action
            


     # same action like invoice


    def action_view_lease(self, leases=False):
        if not leases:
            leases = self.mapped('lease_ids')
        action = self.env['ir.actions.actions']._for_xml_id('real_estate.action_view_lease')
        if len(leases) > 1:
            action['domain'] = [('id', 'in', leases.ids)]
        elif len(leases) == 1:
            form_view = [(self.env.ref('real_estate.view_lease_form').id, 'form')]
            if 'views' in action:
                action['views'] = form_view + [(state,view) for state,view in action['views'] if view != 'form']
            else:
                action['views'] = form_view
            action['res_id'] = leases.id
        else:
            action = {'type': 'ir.actions.act_window_close'}

        context = {
            'default_move_type': 'out_lease',
        }
        action['context'] = context
        return action
       

    def _cron_increase_rent(self):
        """Scheduled action - increase rent for all properties by 10%"""
        for property in self.search([]):
            new_rent = property.price * 1.10
            property.write({'price': new_rent})

    
    @api.constrains('price')
    def _check_price(self):
        for record in self:
            if record.price <= 0:
                raise ValidationError("Price must be a positive value.")

    @api.constrains('bedrooms')
    def _check_bedrooms(self):
        for record in self:
            if record.bedrooms <= 5:
                raise ValidationError("Bedrooms must be greater than 5.")

    @api.constrains('available_from')
    def _check_available_from(self):
        for record in self:
            today = fields.Datetime.now()
            if record.available_from <= today:
                raise ValidationError("Available from date must be in the future.")
           
   

  
    def bulk_assign_mark_available(self):

        self.ensure_one()
        self.write({
            'available': True,
           
        })

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Assignments Complete',
                'message': f'Successfully marked property {self.name} as available.',
                'type': 'success',
                'next': {'type': 'ir.actions.act_window_close'},
            }
        }

    def action_print_property_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_report_property_summary').report_action(self)
