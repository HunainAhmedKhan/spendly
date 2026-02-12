from odoo import api, fields, models


class SaleOrderLine(models.Model):
	_name = "sale.order.line"
	_inherit = ["sale.order.line", "reference.uom.mixin"]
	uom_field_name = 'product_uom'
	qty_field_name = 'product_uom_qty'

	qty_delivered_ref_uom = fields.Float(string='Ref. Delivered', compute='_compute_qty_delivered_billed_ref_uom')
	qty_invoiced_ref_uom = fields.Float(string='Ref. Billed', compute='_compute_qty_delivered_billed_ref_uom')

	@api.depends('qty_delivered', 'qty_invoiced')
	def _compute_qty_delivered_billed_ref_uom(self):
		for record in self:
			_, uom = record._get_product_and_uom()
			record.qty_delivered_ref_uom = uom._compute_quantity(record.qty_delivered, record.reference_uom, round=False)
			record.qty_invoiced_ref_uom = uom._compute_quantity(record.qty_invoiced, record.reference_uom, round=False)
