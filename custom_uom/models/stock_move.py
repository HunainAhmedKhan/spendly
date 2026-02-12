from odoo import api, fields, models


class StockMove(models.Model):
	_name = "stock.move"
	_inherit = ["stock.move", "reference.uom.mixin"]
	uom_field_name = 'product_uom'
	qty_field_name = 'product_uom_qty'

	quantity_done_ref_uom = fields.Float(string='Ref. Done', compute='_compute_qty_done_ref_uom', inverse='_inverse_quantity_done_ref_uom')

	@api.depends('quantity')
	def _compute_qty_done_ref_uom(self):
		for record in self:
			_, uom = record._get_product_and_uom()
			record.quantity_done_ref_uom = uom._compute_quantity(record.quantity, record.reference_uom, round=False)

	@api.onchange('quantity_done_ref_uom')
	def _inverse_quantity_done_ref_uom(self):
		for record in self:
			_, uom = record._get_product_and_uom()
			record.quantity = record.reference_uom._compute_quantity(record.quantity_done_ref_uom, uom, round=False)


class StockMoveLine(models.Model):
	_name = "stock.move.line"
	_inherit = ["stock.move.line", "reference.uom.mixin"]
	uom_field_name = 'product_uom_id'
	qty_field_name = 'qty_done'

	reserved_uom_qty_ref_uom = fields.Float(string='Ref. Reserved')

	@api.depends('reserved_uom_qty')
	def _compute_qty_reserved_ref_uom(self):
		for record in self:
			_, uom = record._get_product_and_uom()
			record.reserved_uom_qty_ref_uom = uom._compute_quantity(record.reserved_uom_qty, record.reference_uom, round=False)
