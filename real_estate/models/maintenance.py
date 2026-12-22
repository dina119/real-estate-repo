from odoo import models, fields, api
from odoo.exceptions import AccessError , ValidationError
from datetime import timedelta

class MaintenanceRequest(models.Model):
    _name = 'maintenance.request'
    _description = 'Property Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char(readonly=True, default='New')
    property_id = fields.Many2one(related='lease_id.property_id', store=True)
    lease_id = fields.Many2one('real_estate.lease',domain="[('state', '=', 'active')]")
    tenant_id = fields.Many2one(related='lease_id.tenant_id', store=True)
    last_reminder_sent = fields.Date(string='Last Reminder Sent', readonly=True)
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
    actual_cost = fields.Float(string="Actual Cost")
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

    def _cron_auto_complete_maintenance(self):
        """Scheduled action - complete maintenance requests whose scheduled date has passed"""

        today = fields.Date.today()

        complete_schedule_date = self.search([
            ('scheduled_date', '<', today)
        ])

        if complete_schedule_date:
            for request in complete_schedule_date:
                request.write({'state': 'done'})

        requests_without_date = self.search([
            ('scheduled_date', '=', False)
        ])

        if requests_without_date:
            for request in requests_without_date:
                request.write({
                    'scheduled_date': today + timedelta(days=1),
                    'state': 'in_progress'
                })

    # def _cron_send_email_reminder(self):
    #     template_xml_id='real_estate.email_template_maintenance'
    #     if not template_xml_id:
    #         return
            
    #     template = self.env.ref(template_xml_id, raise_if_not_found=False)
    #     if not template:
    #         return
    #     user=self.env.user
    #     maintenance_requests=self.search([ ('assigned_to','=',user.id)])
    #     for maintenance in maintenance_requests:
    #         if not maintenance.assigned_to.email:
    #             maintenance.message_post(body="Could not send reminder: maintenance worker has no email.")
    #             continue
    #         template.send_mail(maintenance.id, force_send=True)
    #         maintenance.last_reminder_sent = fields.Date.today()



    
    
      
    @api.model
    def _cron_send_email_reminder(self):

        template_xml_id = 'real_estate.email_template_maintenance'
        template = self.env.ref(template_xml_id, raise_if_not_found=False)
        if not template:
            return
        requests = self.sudo().search([('assigned_to', '!=', False) ])
        users = requests.mapped('assigned_to')
        for user in users:
            if not user.email:
                continue
            user_requests = self.sudo().search([ ('assigned_to', '=', user.id)])
            template.sudo().send_mail(user.id, force_send=True)

            if mail_id:
                for request in user_requests:
                    request.message_post( body=f"Email sent to maintenance user {user.name}." )