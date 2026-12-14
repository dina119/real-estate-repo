from odoo import models, fields, api
from odoo.exceptions import AccessError


class PaymentMethods(models.Model):
    _name = 'payment.methods'

    name = fields.Char(string='Lease Reference', required=True)
