from odoo import fields, models


class LlmAiModels(models.Model):
    _name = 'llm.ai.models'

    store_id = fields.Many2one('llm.shopify.store')
    setting = fields.Text()
