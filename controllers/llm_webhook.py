import traceback, werkzeug, logging, hmac, hashlib, json, base64
from odoo import http
from odoo.http import request, Response
from ..services.Auth.auth import verify_webhook

_logger = logging.getLogger(__name__)


class NSProductVariantWebhook(http.Controller):
    @http.route("/webhook/llms_txt/uninstalled/<int:store_id>", auth="public", type="json", csrf=False, cors="*",
                save_session=False)
    def store_uninstalled(self, store_id):
        try:
            if verify_webhook():
                store = request.env['llm.shopify.store'].sudo().search([('id', '=', int(store_id))], limit=1)
                if store:
                    store.sudo().write({
                        'web_pixel_id': None,
                        'install_status': False,
                        'first_install': True,
                    })
        except Exception as e:
            pass
        return True

    @http.route('/webhook/ns_meta/customers_redact', type='http', auth="public", csrf=False, save_session=False)
    def ns_meta_customers_redact(self):
        return Response('success', status=200)

    @http.route('/webhook/ns_meta/customers_data_request', type='json', auth="public", csrf=False,
                save_session=False)
    def ns_meta_customers_data_redact(self):
        return Response('success', status=200)

    @http.route('/webhook/ns_meta/shop_redact', type='json', auth="public", csrf=False,
                save_session=False)
    def ns_meta_shop_data_redact(self):
        try:
            self.verify_subs_webhook()
            return Response('', status=200)
        except Exception as e:
            _logger.error(traceback.format_exc())
        return werkzeug.wrappers.Response(status=401)

    @staticmethod
    def verify_subs_webhook():
        secret_key = request.env['ir.config_parameter'].sudo().get_param('nestllms.llm_api_secret_key')
        digest = hmac.new(
            secret_key.encode('utf-8'),
            request.httprequest.data,
            hashlib.sha256
        ).digest()
        computed_hmac = base64.b64encode(digest)
        if not hmac.compare_digest(computed_hmac,
                                   request.httprequest.headers.get('X-Shopify-Hmac-Sha256').encode('utf-8')):
            _logger.error('Secret key is not verified')
            raise Exception('Secret key is not verified')
        return True