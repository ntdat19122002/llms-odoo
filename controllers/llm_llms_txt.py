from odoo import http
from odoo.http import request, Response
from ..services.Store.ShopifyStore import get_store_by_url

class LlmLlmsTxt(http.Controller):
    @http.route('/llm/llms_txt/<string:store_url>', type='http', auth='public', methods=['GET'])
    def get_llms_txt(self, store_url, **kw):
        store = get_store_by_url(store_url)
        if not store:
            return Response("Store not found", status=404)

        llms_txt = request.env['llm.llms.txt'].sudo().search([('store_id', '=', store.id)], limit=1)
        if not llms_txt:
            return Response("llms.txt not found for this store", status=404)

        return Response(llms_txt.content, content_type='text/plain')
