from odoo import fields, models


class LlmContent(models.Model):
    _name = 'llm.content.setting'

    store_id = fields.Many2one('llm.shopify.store')
    setting = fields.Text()
