from odoo import models, fields, api
from odoo.exceptions import UserError
from odoo.exceptions import AccessError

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
    age=fields.Integer(string='Age')
    notes = fields.Text(string='Notes')
    active = fields.Boolean(string='Active', default=True)
    paid_amount=fields.Float(string='Paid Amount',compute='_compute_paid_amount')
    lease_ids = fields.One2many('real_estate.lease', 'tenant_id', string='Leases')    
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True )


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
   
    def write(self, vals):
        if 'date_of_birth' in vals:
            birth_date = fields.Date.to_date(vals.get('date_of_birth'))
            vals['age'] = fields.Date.today().year - birth_date.year
        return super(Tenant, self).write(vals)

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

             
        

            

    