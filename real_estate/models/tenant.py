from odoo import models, fields, api
from odoo.exceptions import UserError
from odoo.exceptions import AccessError
from odoo.exceptions import ValidationError
class Tenant(models.Model):
    _name = 'real_estate.tenant'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Real Estate Tenant'
    _order = 'name asc'
    
    # === CORE FIELDS ===
    name = fields.Char(string='Tenant Name', required=True, index=True ,tracking=True)
    email = fields.Char(string='Email', index=True,tracking=True)
    phone = fields.Char(string='Phone Number')
    mobile = fields.Char(string='Mobile Number')
    city = fields.Char(string='City')
    date_joined = fields.Date(string='Date Joined', default=fields.Date.today, readonly=True)
    date_of_birth = fields.Date(string='Date of Birth',tracking=True)
    age=fields.Integer(string='Age',compute='_compute_age')
    notes = fields.Text(string='Notes')
    active = fields.Boolean(string='Active', default=True)
    paid_amount=fields.Float(string='Paid Amount',compute='_compute_paid_amount')
    lease_ids = fields.One2many('real_estate.lease', 'tenant_id', string='Leases')   
    lease_count=fields.Integer(string="Lease Count", compute='_get_leases') 
    user_id = fields.Many2one('res.users', string='Related User', index=True)
    created_from_api=fields.Boolean(string='Created from API', default=False)
    prefered_payment_methods = fields.Many2one(
    'payment.methods',
    string='Payment Method'
   )
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type' )

    _sql_constraints = [
        ('email_unique', 'UNIQUE(email)', 'Email must be unique! This email is already registered.'),
    ]
    def Get_Tenant_Name(self):
        """Mark property as available"""
        if not self.env.user.has_group('real_estate.group_tenant_manager'):
            raise AccessError("Only tenant Managers can mark tenan name as available.")
        for record in self:
            if record.active==True:
                record.write({'notes': 'is active',})
            else:
                record.write({'notes': record.name,})


    @api.model
    def create(self, vals):
             birth_date = fields.Date.to_date(vals.get('date_of_birth'))
             vals['age'] = fields.Date.today().year - birth_date.year
             email = vals.get('email')
             if not email  :
                  raise UserError("Email is required")
             return super(Tenant, self).create(vals)
   
    # def write(self, vals):
    #     if 'date_of_birth' in vals:
    #         birth_date = fields.Date.to_date(vals.get('date_of_birth'))
    #         vals['age'] = fields.Date.today().year - birth_date.year
    #     return super(Tenant, self).write(vals)

    def copy(self, default=None):
        if self.property_type=='villa':
             raise UserError("property type is villa, cannot duplicate")
        else:
             default = dict(default or {})
             default.update({
             'notes': 'Not villa',
             })
        return super().copy(default)

    @api.depends('lease_ids.state', 'lease_ids.monthly_rent')
    def _compute_paid_amount(self):
        for record in self:
            # This filters and sums - reads related records
            active_leases = record.lease_ids.filtered(
                lambda l: l.state == 'active' 
            )
            record.paid_amount = sum(active_leases.mapped('monthly_rent'))


    @api.onchange('property_type')
    def _onchange_proprerty_type(self):
         if self.property_type :
              self.notes=self.property_type

    @api.depends('lease_ids')
    def _get_leases(self):
        for lease  in self:
            lease.lease_count=len(lease.lease_ids)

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

    @api.depends('date_of_birth')
    @api.constrains('age')
    def _compute_age(self):
        for record in self:
            if record.date_of_birth:
                today = fields.Date.today()
                birth_date = fields.Date.to_date(record.date_of_birth)
                age = fields.Date.today().year - birth_date.year
                if age < 20:
                    raise ValidationError("Date of birth cannot be less than 20 year.")
                
                record.age = age
            else:
                record.age = 0

    @api.constrains('phone','mobile')
    def _check_phone_mobile(self):
        for record in self:
            if record.phone == record.mobile:
                raise ValidationError("phone and mobile cannot be the same.")
    
    def action_print_tenant_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_report_tenant_summary').report_action(self)



             
        

            

    