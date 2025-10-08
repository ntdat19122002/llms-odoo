import logging
from odoo import models, fields

_logger = logging.getLogger(__name__)


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    llm_api_key = fields.Char("API Key", config_parameter="nestllms.llm_api_key")
    llm_api_secret_key = fields.Char("Secret Key", config_parameter="nestllms.llm_api_secret_key")
    llm_api_version = fields.Char("API Version", config_parameter="nestllms.llm_api_version")
    llm_webhook_base_url = fields.Char("Webhook URL", config_parameter="nestllms.llm_webhook_base_url")
    llm_password_master = fields.Char('Password Master', config_parameter='nestllms.llm_password_master')
