import odoo
from odoo import http, fields
from odoo.http import request
import json
import hmac
from functools import wraps

class RealEstateAPI(http.Controller):

    @http.route('/api/properties/<int:property_id>', type='http', auth='public', methods=['GET'], csrf=False)
    # @validate_token
    def get_property(self, property_id):
        """
        GET http://localhost:8017/api/properties/23
        """
        try:
            prop = request.env['real_estate.property'].sudo().browse(property_id)
            
            if not prop.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Property not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': prop.id,
                    'name': prop.name,
                    'description': prop.description,
                    'price': prop.price,
                    'state': prop.state if hasattr(prop, 'state') else ('available' if prop.available else 'rented')
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )


    @http.route('/api/leases/<int:lease_id>', type='http', auth='public', methods=['GET'], csrf=False)
    # @validate_token
    def get_lease(self, lease_id):
        """
        GET http://localhost:8017/api/leases/23
        """
        try:
            lease = request.env['real_estate.lease'].sudo().browse(lease_id)
            lease_payments=request.env['lease.payment'].sudo().search([('lease_id', '=', lease_id)])
            lease_maintenance=request.env['maintenance.request'].sudo().search([('lease_id', '=', lease_id)])
            if not lease.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Property not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': lease.id,
                    'tenant_name': lease.tenant_id.name,
                    'property_name': lease.property_id.name,
                    'lease_payments': [{'id': payment.id, 'amount': payment.amount} for payment in lease_payments],
                    'lease_maintenance': [{'id': maintenance.id, 'description': maintenance.description} for maintenance in lease_maintenance]
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )


        
# get contact from respartner while is_tenant=true
    @http.route('/api/contacts', type='http', auth='public', methods=['GET'], csrf=False)
    def get_contacts(self):
        """
        GET http://localhost:8017/api/contacts
        """
        try:
            
            
            contacts = request.env['res.partner'].sudo().search([('Is_Tenant', '=', True)])
            list = []
            for contact in contacts:
                list.append({
                   'id': contact.id,
                  'name': contact.name,
                  'email': contact.email,
                   'phone': contact.phone
               })

            
            data = {
                'status': 'success',
                'data': list
            }
         
               
            
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )

   












