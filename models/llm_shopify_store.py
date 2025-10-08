import json
import logging
import time
import traceback
import hashlib
import json
from odoo.http import request
from ..services.Store.ShopifyStore import get_store_by_url
from ..utils.Lllms.llms import makeLlmsTxtContent

_logger = logging.getLogger(__name__)
from odoo import fields, models
import shopify

topics = {
    "uninstall": {
        "name": "app/uninstalled",
        "path": "/webhook/llms_txt/uninstalled"
    },
}


def hash_sha_256(input_string):
    clean_email = input_string.strip().lower()
    hashed_email = hashlib.sha256(clean_email.encode('utf-8')).hexdigest()
    return hashed_email

class LlmShopifyStore(models.Model):
    _name = 'llm.shopify.store'

    name = fields.Char()
    email = fields.Char()
    store_url = fields.Char()
    primary_domain = fields.Char()
    install_status = fields.Boolean(default=True)
    timezone = fields.Char()
    shopify_access_token = fields.Char(groups='app_base.nestscale_access_token_manager')
    shop_id = fields.Char()
    currency = fields.Char()
    first_install = fields.Boolean(default=True)
    webhook_updated = fields.Boolean(default=True)
    webhook_ids = fields.Char()
    primary_locale = fields.Char()
    country = fields.Char()
    phone = fields.Char()
    current_app_installation = fields.Char()

    def init_nest_llms_txt_shopify_session(self):
        api_version = self.env["ir.config_parameter"].sudo().get_param("nestllms.llm_api_version")
        new_session = shopify.Session(version=api_version, token=self.shopify_access_token, shop_url=self.store_url)
        shopify.ShopifyResource.activate_session(new_session)
        return new_session

    def update_store_info(self):
        self.init_nest_llms_txt_shopify_session()
        shop = shopify.Shop.current()
        data = {
            'email': shop.email,
            'timezone': shop.timezone,
            'name': shop.name,
            'currency': shop.currency,
            'primary_domain': shop.domain,
            'shop_id': shop.id,
            'country': shop.country,
            'primary_locale': shop.primary_locale.split('-')[0] if "-" in shop.primary_locale else shop.primary_locale,
            'phone': shop.attributes['phone'] if shop.attributes['phone'] else False
        }
        self.sudo().write(data)
        shopify.ShopifyResource.clear_session()
        return True

    def make_default_setting(self):
        ai_models = self.env['llm.ai.models'].sudo().search([('store_id', '=', self.id)], limit=1)
        if not ai_models:
            ai_models.create({
                'store_id': self.id,
                'setting': 	'{"ChatGPT": true, "Claude": true, "Gemini": true, "Perplexity": true, "DeepSeek": true}'
            })
        content_setting = self.env['llm.content.setting'].sudo().search([('store_id', '=', self.id)], limit=1)
        if not content_setting:
            content_setting.create({
                'store_id': self.id,
                'setting': '{"products": {"status": true, "applyTo": "allProduct", "applyObject": []}, "collections": {"status": false, "applyTo": "allCollection", "applyObject": []}, "blogs": {"status": false, "applyTo": "exceptSelectedBlog", "applyObject": []}, "allPages": false}'
            })

        content = makeLlmsTxtContent(self, json.loads(content_setting.setting))
        llms_txt = self.env['llm.llms.txt'].sudo().search([('store_id', '=', self.id)], limit=1)
        if not llms_txt:
            llms_txt.create({
                'store_id':self.id,
                'content': content
            })
        else:
            llms_txt.write({
                'content': content
            })


    def write(self, vals):
        res = super(LlmShopifyStore, self).write(vals)
        for rec in self:
            if 'install_status' in vals:
                action = 'update_install_status' if vals['install_status'] else 'update_uninstall_status'
                try:
                    self.env['marketing.action.history'].sudo().create_customer_trace(rec, 'nestllms', action)
                except Exception as e:
                    a = 0
            # if 'plan_id' in vals:
            #     try:
            #         self.env['marketing.action.history'].sudo().create_customer_trace(rec, 'nestllms',
            #                                                                           'update_plan')
            #     except Exception as e:
            #         a = 0
        return res

    def register_webhook(self):
        try:
            self.ensure_one()
            webhook_ids = []
            session = self.init_nest_llms_txt_shopify_session()
            existing_webhooks = shopify.Webhook.find(limit=100)
            webhook_base_url = self.env["ir.config_parameter"].sudo().get_param("product_variant.pv_webhook_base_url")
            if not len(existing_webhooks) > 0:
                for t in topics:
                    topic = topics[t]
                    full_path = webhook_base_url + topic["path"] + "/" + str(self.id)
                    webhook = shopify.Webhook()
                    webhook.topic = topic["name"]
                    webhook.address = full_path
                    webhook.format = "json"
                    webhook.save()
                    if webhook.id:
                        webhook_ids.append(webhook.id)
                if len(webhook_ids) > 0:
                    self.webhook_ids = ",".join(map(str, webhook_ids))
        except Exception as e:
            return False
        shopify.ShopifyResource.clear_session()

    def get_plan_name(self):
        return 'free'