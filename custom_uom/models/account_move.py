from odoo import models


class AccountMoveLine(models.Model):
	_name = "account.move.line"
	_inherit = ["account.move.line", "reference.uom.mixin"]
	uom_field_name = 'product_uom_id'
	qty_field_name = 'quantity'
