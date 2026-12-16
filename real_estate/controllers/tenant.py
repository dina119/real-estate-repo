from odoo import http
from odoo.http import request
from werkzeug.urls import url_quote
from odoo.addons.portal.controllers.portal import CustomerPortal

class TenantController(http.Controller):
    

    @http.route('/tenants', type='http', auth='public', website=True)
    def property_listing(self, **kw):
        """
        Main listing page - shows all available properties
        Real-world: This is your public-facing property search
        """
        # Get filter parameters from URL query string
       

        city = kw.get('city')
        domain = []
        # Fetch properties (sudo for public access)
        tenant = request.env['real_estate.tenant'].sudo()
        tenants = tenant.search(domain, limit=20)
        

        return request.render('real_estate.tenant_listing_page', {
            'tenants': tenants,
        })
    
    
    # @http.route([
    #     '/property/<int:property_id>', 
    #     '/property/<int:property_id>/<slug>'
    # ], type='http', auth='public', website=True)
    # def property_detail(self, property_id, slug=None, **kw):
    #     """
    #     Single property detail page
    #     Real-world: Where users see photos, amenities, request viewings
    #     """
    #     Property = request.env['real_estate.property'].sudo()
    #     property_obj = Property.browse(property_id)
        
    #     if not property_obj.exists() or not property_obj.available:
    #         return request.redirect('/properties')
            
    #     # Generate correct slug
    #     correct_slug = url_quote(property_obj.name.lower().replace(' ', '-'))
        
    #     # Redirect if slug is missing or wrong
    #     if slug != correct_slug:
    #         return request.redirect(f'/property/{property_id}/{correct_slug}')
        
    #     # Get similar properties (same type, nearby price)
    #     similar_domain = [
    #         ('id', '!=', property_id),
    #         ('available', '=', True),
    #         ('property_type', '=', property_obj.property_type),
    #         ('price', '>=', property_obj.price * 0.8),
    #         ('price', '<=', property_obj.price * 1.2),
    #     ]
    #     similar_properties = Property.search(similar_domain, limit=4)
        
    #     return request.render('real_estate.property_detail_page', {
    #         'property': property_obj,
    #         'similar_properties': similar_properties,
    #     })
    
    
    # @http.route('/property/<int:property_id>/request-viewing', 
    #             type='json', auth='public', methods=['POST'], csrf=False)
    # def request_viewing(self, property_id, **kw):
    #     """
    #     AJAX endpoint for viewing request form
    #     Real-world: Captures leads without page reload
    #     """
    #     try:
    #         # Validate input
    #         name = kw.get('name')
    #         email = kw.get('email')
    #         phone = kw.get('phone')
    #         preferred_date = kw.get('preferred_date')
    #         message = kw.get('message', '')
            
    #         if not all([name, email, phone]):
    #             return {'success': False, 'error': 'Missing required fields'}
            
    #         # Create lead in CRM (if module installed)
    #         if request.env['ir.module.module'].sudo().search([
    #             ('name', '=', 'crm'), ('state', '=', 'installed')
    #         ]):
    #             request.env['crm.lead'].sudo().create({
    #                 'name': f'Property Viewing Request - {property_id}',
    #                 'type': 'opportunity',
    #                 'partner_name': name,
    #                 'email_from': email,
    #                 'phone': phone,
    #                 'description': f"""
    #                     Preferred Date: {preferred_date}
    #                     Message: {message}
    #                     Property ID: {property_id}
    #                 """,
    #             })
            
    #         # Send notification email to sales team
    #         property_obj = request.env['real_estate.property'].sudo().browse(property_id)
    #         template = request.env.ref('real_estate.email_template_viewing_request')
    #         template.sudo().send_mail(property_id, force_send=True)
            
    #         return {'success': True, 'message': 'Request submitted successfully'}
            
    #     except Exception as e:
    #         return {'success': False, 'error': str(e)}        


