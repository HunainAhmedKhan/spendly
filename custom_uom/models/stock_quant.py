from odoo import api, fields, models
from math import floor


class StockQuant(models.Model):
	_name = "stock.quant"
	_inherit = ["stock.quant", "reference.uom.mixin"]
	uom_field_name = 'product_uom_id'
	qty_field_name = 'quantity'

	available_quantity_ref_uom = fields.Float(string='Ref. Available Quantity', compute='_compute_available_quantity_ref_uom')

	total_quantity_ref_uom = fields.Float(string='Complete Quantity', compute='_compute_total_quantity_ref_uom')
	remaining_quantity_ref_uom = fields.Float(string='Ref. Remaining Quantity', compute='_compute_remaining_quantity_ref_uom')

	@api.depends('available_quantity')
	def _compute_available_quantity_ref_uom(self):
		for record in self:
			_, uom = record._get_product_and_uom()
			record.available_quantity_ref_uom = uom._compute_quantity(record.available_quantity, record.reference_uom, round=False)

	@api.depends('quantity')
	def _compute_total_quantity_ref_uom(self):
		for record in self:
			_, uom = record._get_product_and_uom()
			record.total_quantity_ref_uom = floor(record.quantity)

	@api.depends('total_quantity_ref_uom')
	def _compute_remaining_quantity_ref_uom(self):
		for record in self:
			_, uom = record._get_product_and_uom()
			record.remaining_quantity_ref_uom = uom._compute_quantity((record.quantity - record.total_quantity_ref_uom), record.reference_uom, round=False)
