from odoo import fields, models


class LlmLlmsTxt(models.Model):
    _name = 'llm.llms.txt'

    store_id = fields.Many2one('llm.shopify.store')
    content = fields.Text()
