from odoo import http
from odoo.http import request, Response
import shopify
import json
from ..services.Store.ShopifyStore import get_store_by_url

class LlmActivation(http.Controller):
    def get_redirect_id(self, store):
        store.init_nest_llms_txt_shopify_session()
        query = '''
        {
          redirects(first: 1, query: "path:/llms.txt") {
            edges {
              node {
                id
              }
            }
          }
        }
        '''
        result = json.loads(shopify.GraphQL().execute(query))
        shopify.ShopifyResource.clear_session()
        if result.get('data', {}).get('redirects', {}).get('edges'):
            return result['data']['redirects']['edges'][0]['node']['id']
        return None

    @http.route('/llm/status', type='json', auth='public')
    def get_status(self, **kw):
        store = get_store_by_url(kw['store_url'])
        if not store:
            return {'status': 'inactive'}
        
        redirect_id = self.get_redirect_id(store)
        if redirect_id:
            return {'status': 'active', 'redirect_id': redirect_id}
        return {'status': 'inactive'}

    @http.route('/llm/activate', type='json', auth='public', methods=['POST'])
    def activate(self, **kw):
        store = get_store_by_url(kw['store_url'])
        if not store:
            return {'error': 'Store not found'}

        store.init_nest_llms_txt_shopify_session()
        base_url = request.env['ir.config_parameter'].sudo().get_param('web.base.url')
        target_url = f'{base_url}/llm/llms_txt/{store.store_url}'

        redirect_id = self.get_redirect_id(store)

        if redirect_id:
            # Deactivate
            mutation = f'''
            mutation redirectDelete($id: ID!) {{
              redirectDelete(id: $id) {{
                deletedRedirectId
                userErrors {{ field message }}
              }}
            }}
            '''
            variables = {"id": redirect_id}
            result = json.loads(shopify.GraphQL().execute(mutation, variables))
            shopify.ShopifyResource.clear_session()
            return {'status': 'inactive'}
        else:
            # Activate
            mutation = '''
            mutation redirectCreate($redirect: RedirectInput!) {
              redirectCreate(redirect: $redirect) {
                redirect { id }
                userErrors { field message }
              }
            }
            '''
            variables = {
                "redirect": {
                    "path": "/llms.txt",
                    "target": target_url
                }
            }
            result = json.loads(shopify.GraphQL().execute(mutation, variables))
            shopify.ShopifyResource.clear_session()
            return {'status': 'active'}
