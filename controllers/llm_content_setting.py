import json
from odoo import http
import logging
import traceback

from odoo.http import request
from ..services.Auth.auth import verify_request
from ..services.Store.ShopifyStore import get_store_by_url
from ..utils.Lllms.llms import makeLlmsTxtContent

_logger = logging.getLogger(__name__)

class LlmContentSetting(http.Controller):
    @http.route('/llm/content_setting', type='json', auth='public')
    def content_setting(self,**kw):
        try:
            verify_request()
            store = get_store_by_url(kw['store_url'])
            print(store)
            ai_models = request.env['llm.content.setting'].sudo().search([('store_id', '=', store.id)], limit=1)
            if ai_models:
                return {
                    'setting': json.loads(ai_models.setting)
                }
            return {
                'error': 'AI Models not found'
            }
        except Exception as e:
            _logger.error(traceback.format_exc())
        return {
            'error': 'Something went error'
        }

    @http.route('/llm/content_setting/update', type='json', auth='public', methods=['POST'])
    def content_setting_create(self,**kw):
        try:
            verify_request()
            store = get_store_by_url(kw['store_url'])
            ai_models = request.env['llm.content.setting'].sudo().search([('store_id', '=', store.id)], limit=1)

            if not ai_models:
                ai_models.sudo().create({
                    'store_id': store.id,
                    'setting': json.dumps(kw['setting'])
                })
            else:
                ai_models.sudo().write({
                    'setting': json.dumps(kw['setting'])
                })

            content = makeLlmsTxtContent(store, kw['setting'])
            llms_txt = request.env['llm.llms.txt'].sudo().search([('store_id', '=', store.id)], limit=1)
            if not llms_txt:
                request.env['llm.llms.txt'].sudo().create({
                    'store_id': store.id,
                    'content': content
                })
            else:
                llms_txt.sudo().write({
                    'content': content
                })

            return {'message': 'Content setting updated'}
        except Exception as e:
            _logger.error(traceback.format_exc())

            return {
                'error': 'Something went error'
            }
