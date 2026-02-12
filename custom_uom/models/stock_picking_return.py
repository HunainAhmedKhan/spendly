from odoo import models


class ReturnPickingLine(models.TransientModel):
	_name = "stock.return.picking.line"
	_inherit = ["stock.return.picking.line", "reference.uom.mixin"]
	uom_field_name = 'uom_id'
	qty_field_name = 'quantity'
