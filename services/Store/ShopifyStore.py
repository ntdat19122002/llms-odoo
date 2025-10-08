from odoo.http import request

def get_store_by_url(store_url):
    return request.env['llm.shopify.store'].sudo().search([('store_url', '=', store_url)])