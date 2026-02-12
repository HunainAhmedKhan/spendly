from math import floor

from odoo import api, fields, models


class ProductProduct(models.Model):
	_name = "product.product"
	_inherit = ["product.product", "reference.uom.mixin"]
	product_field = 'product_tmpl_id'
	uom_field_name = 'uom_id'
	qty_field_name = 'qty_available'

	free_qty_ref_uom = fields.Float(string="Ref. Free to use", compute='_compute_qty_free_incoming_outoing_billed_ref_uom')
	incoming_qty_ref_uom = fields.Float(string="Ref. Incoming", compute='_compute_qty_free_incoming_outoing_billed_ref_uom')
	outgoing_qty_ref_uom = fields.Float(string="Ref. Outgoing", compute='_compute_qty_free_incoming_outoing_billed_ref_uom')
	virtual_available_ref_uom = fields.Float(string="Ref. Forecasted", compute='_compute_qty_free_incoming_outoing_billed_ref_uom')

	total_quantity_ref_uom = fields.Float(string='Complete Quantity', compute='_compute_total_quantity_ref_uom')
	remaining_quantity_ref_uom = fields.Float(string='Ref. Remaining Quantity', compute='_compute_remaining_quantity_ref_uom')

	@api.depends('qty_available')
	def _compute_total_quantity_ref_uom(self):
		for record in self:
			_, uom = record._get_product_and_uom()
			record.total_quantity_ref_uom = floor(uom._compute_quantity(record.qty_available, record.reference_uom, round=False))

	@api.depends('total_quantity_ref_uom')
	def _compute_remaining_quantity_ref_uom(self):
		for record in self:
			_, uom = record._get_product_and_uom()
			record.remaining_quantity_ref_uom = record.qty_available - record.reference_uom._compute_quantity(record.total_quantity_ref_uom, uom, round=False)

	@api.depends('free_qty', 'incoming_qty', 'outgoing_qty')
	def _compute_qty_free_incoming_outoing_billed_ref_uom(self):
		for record in self:
			_, uom = record._get_product_and_uom()
			record.free_qty_ref_uom = uom._compute_quantity(record.free_qty, record.reference_uom, round=False)
			record.incoming_qty_ref_uom = uom._compute_quantity(record.incoming_qty, record.reference_uom, round=False)
			record.outgoing_qty_ref_uom = uom._compute_quantity(record.outgoing_qty, record.reference_uom, round=False)
			record.virtual_available_ref_uom = uom._compute_quantity(record.virtual_available, record.reference_uom, round=False)
