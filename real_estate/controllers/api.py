import odoo
from odoo import http, fields
from odoo.http import request
import json
import hmac
from functools import wraps
from datetime import datetime

class RealEstateAPI(http.Controller):

    @http.route('/api/properties/<int:property_id>', type='http', auth='user', methods=['GET'], csrf=False)
    # @validate_token
    def get_property(self, property_id):
        """
        GET http://localhost:8017/api/properties/23
        """
        try:
            today = datetime.today()
            if datetime.today().weekday() == 3:
                return request.make_response(
                    json.dumps({
                        'status': 'error',
                        'message': 'Today is a holiday. API is unavailable.'
                    }),
                    headers={'Content-Type': 'application/json'},
                    status=403
                )
            prop = request.env['real_estate.property'].browse(property_id)
            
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



    @http.route('/api/properties/available/<int:property_id>', type='http', auth='user', methods=['POST'], csrf=False)
    # @validate_token
    def mark_property_as_available(self, property_id):
        """
        PUT http://localhost:8017/api/properties/available/7
        """
        try:
            today = datetime.today()
            if datetime.today().weekday() == 3:
                return request.make_response(
                    json.dumps({
                        'status': 'error',
                        'message': 'Today is a holiday. API is unavailable.'
                    }),
                    headers={'Content-Type': 'application/json'},
                    status=403
                )
            prop = request.env['real_estate.property'].browse(property_id)
            prop.mark_as_available()
            
            if not prop.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Property not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            message = {
                'status': 'success',
                'message_text': 'Property marked as available',
              
            }
            return request.make_response(
                json.dumps(message),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )



    
    @http.route('/api/leases/<int:lease_id>', type='http', auth='user', methods=['GET'], csrf=False)
    # @validate_token
    def get_lease(self, lease_id):
        """
        GET http://localhost:8017/api/leases/23
        """
        try:
            lease = request.env['real_estate.lease'].browse(lease_id)
            lease_payments=request.env['lease.payment'].search([('lease_id', '=', lease_id)])
            lease_maintenance=request.env['maintenance.request'].search([('lease_id', '=', lease_id)])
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
    @http.route('/api/contacts', type='http', auth='user', methods=['GET'], csrf=False)
    def get_contacts(self):
        """
        GET http://localhost:8017/api/contacts
        """
        try:
            
            
            contacts = request.env['res.partner'].search([('Is_Tenant', '=', True)])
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

    
    @http.route('/api/properties/create', type='json', auth='user', methods=['POST'], csrf=False)
    def create_property(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs)
            if not params.get('external_id'):
                return {
                    'status': 'error',
                    'message': 'External ID is required'
                }
            
            if not params.get('name') or not params.get('price'):
                return {
                    'status': 'error',
                    'message': 'Name and price are required'
                }
            property_obj = request.env['real_estate.property'].create({
                'name': params.get('name'),
                'price': params.get('price'),
                'bedrooms': params.get('bedrooms', 0),
                'property_type': params.get('property_type', 'house'),
                'external_id': params.get('external_id'),
                'created_from_api': True
            })
            return {
                'status': 'success',
                'message': 'Property created successfully',
                'data': {
                    'property_id': property_obj.id,
                    'name': property_obj.name,
                    'external_id': property_obj.external_id
                }
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
        
    
    @http.route('/api/tenants/create', type='json', auth='user', methods=['POST'], csrf=False)
    def create_tenant(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs)
            if not params.get('external_id'):
                return {
                    'status': 'error',
                    'message': 'External ID is required'
                }
            
            if not params.get('name') or not params.get('email'):
                return {
                    'status': 'error',
                    'message': 'Name and email are required'
                }
            property_obj = request.env['real_estate.tenant'].create({
                'name': params.get('name'),
                'email': params.get('email'),
                'phone': params.get('phone'),
                'date_of_birth':params.get('date_of_birth'),
                'created_from_api': True,
            })
            return {
                'status': 'success',
                'message': 'Tenant created successfully',
                'data': {
                    'tenant_id': property_obj.id,
                    'name': property_obj.name,
                    'email': property_obj.email,
                    'phone': property_obj.phone,
                    'date_of_birth': property_obj.date_of_birth,
                    'created_from_api': True
                }
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

    @http.route('/api/leases/AtRisk/<int:lease_id>', type='http', auth='user', methods=['POST'], csrf=False)
    # @validate_token
    def mark_lease_as_at_risk(self, lease_id):
        """
        PUT http://localhost:8017/api/leases/AtRisk/7
        """
        try:
            
            lease = request.env['real_estate.lease'].browse(lease_id)
            lease.MarkAsAtRisk()
            
            if not lease.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Lease not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            message = {
                'status': 'success',
                'message_text': 'Lease marked as at risk',
              
            }
            return request.make_response(
                json.dumps(message),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )


    @http.route('/api/payment/create', type='json', auth='user', methods=['POST'], csrf=False)
    def create_lease_payment(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs)
            # If not params.get('external_id'):
            # #     return {
            # #         'status': 'error',
            # #         'message': 'External ID is required'
            # #     }
            
          
            payment_obj = request.env['lease.payment'].create({
                'lease_id': params.get('lease_id'),
                'due_date': params.get('due_date'),
                'amount': params.get('amount', 0),
                # 'external_id': params.get('external_id'),
            })
            return {
                'status': 'success',
                'message': 'Payment created successfully',
                # 'data': {
                #     'payment_id': payment_obj.id,
                #     'name': payment_obj.name,
                #     'amount': payment_obj.amount,
                #     'due_date': payment_obj.due_date,
                #     # 'external_id': payment_obj.external_id
                # }
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
       

    @http.route('/api/properties/list', type='json', auth='user', methods=['POST'], csrf=False)
    def list_properties(self, **kwargs):
        try:
            params = kwargs
            domain = []
            if params.get('min_price'):
                domain.append(('price', '>=', params['min_price']))
            if params.get('max_price'):
                domain.append(('price', '<=', params['max_price']))
            if params.get('property_type'):
                domain.append(('property_type', '=', params['property_type']))
            
            properties = request.env['real_estate.property'].search(
                domain, 
            )
            data = []
            for prop in properties:
                data.append({
                    'id': prop.id,
                    'name': prop.name,
                    'price': prop.price,
                    'bedrooms': prop.bedrooms,
                    'property_type': prop.property_type,
                    'available': prop.available,
                })
            
            return {
                'status': 'success',
                'count': len(data),
                'data': data
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

    @http.route('/api/tenants/list', type='json', auth='user', methods=['POST'], csrf=False)
    def list_tenants(self, **kwargs):
        try:
            params = kwargs
            domain = []
            if params.get('phone'):
                domain.append(('phone', 'ilike', params['phone']))
           
            
            tenants = request.env['real_estate.tenant'].search(domain)
            data = []
            for tenant in tenants:
                data.append({
                    'phone': tenant.phone,
                  
                })
            
            return {
                'status': 'success',
                'count': len(data),
                'data': data
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

    @http.route('/api/login', type='json', auth='public', methods=['POST'], csrf=False)
    def login(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs) if kwargs else {}
            db = params.get('db') or request.db
            login = params.get('login')
            password = params.get('password')

            if not db or not login or password is None:
                return {
                    'status': 'error',
                    'message': 'db, login and password are required'
                }

            request.session.authenticate(db, login, password)
            if request.session.uid is None:
                return {
                    'status': 'error',
                    'message': 'Authentication failed'
                }
            print("request.session.uid:", request.session.uid)
            request.session.db = db
            registry = odoo.modules.registry.Registry(db)
            with registry.cursor() as cr:
                return {
                    'status': 'success',
                    'session_id': request.session.sid
                }

        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }









    















