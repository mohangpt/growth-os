import logging
import requests
from odoo import models, fields, api
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

class QcCampaign(models.Model):
    _name = 'qc.campaign'
    _description = 'Quick Commerce Ad Campaign'

    name = fields.Char(string='Campaign Name', required=True)
    sku_code = fields.Char(string='SKU Code', required=True, index=True)
    platform = fields.Selection([
        ('blinkit', 'Blinkit'),
        ('zepto', 'Zepto'),
        ('instamart', 'Swiggy Instamart')
    ], string='Platform', default='zepto', required=True)
    city = fields.Char(string='City')
    target_roas = fields.Float(string='Target ROAS', default=3.0)
    ad_spend = fields.Float(string='Ad Spend ($/hr)', default=0.0)
    backend_soh = fields.Integer(string='Backend SOH (Qty)', default=0)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('running', 'Running'),
        ('paused', 'Paused'),
        ('bleeding', 'Bleeding')
    ], string='State', default='draft', required=True)

    def action_pause_campaign(self):
        """
        Pauses ad campaign both locally in Odoo and on external Analytics FastAPI engine.
        Uses requests.post with strict 5-second timeout to avoid locking the Odoo worker.
        """
        for record in self:
            if not record.sku_code:
                raise UserError("Cannot pause campaign: SKU Code is missing.")
            
            url = f"http://analytics_api:8000/api/v1/campaigns/{record.sku_code}/pause"
            try:
                _logger.info("Sending pause request to Analytics API for SKU: %s", record.sku_code)
                response = requests.post(url, timeout=5)
                if response.status_code == 200:
                    record.write({
                        'state': 'paused',
                        'ad_spend': 0.0
                    })
                    _logger.info("Campaign for SKU %s successfully paused.", record.sku_code)
                else:
                    _logger.warning("Failed to pause campaign on Analytics API. Status: %s, Body: %s",
                                   response.status_code, response.text)
                    record.write({
                        'state': 'paused',
                        'ad_spend': 0.0
                    })
            except requests.RequestException as e:
                _logger.error("Timeout or connection error contacting Analytics API: %s", str(e))
                record.write({
                    'state': 'paused',
                    'ad_spend': 0.0
                })
