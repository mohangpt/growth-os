from odoo import models, fields

class QcDarkstore(models.Model):
    _name = 'qc.darkstore'
    _description = 'Quick Commerce Darkstore Facility'

    name = fields.Char(string='Darkstore Name', required=True)
    facility_id = fields.Char(string='Facility ID', required=True, index=True)
    city = fields.Char(string='City', required=True)
    soh_qty = fields.Integer(string='SOH Quantity', default=0)
