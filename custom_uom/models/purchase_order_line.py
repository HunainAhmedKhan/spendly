from odoo import api, fields, models


class PurchaseOrderLine(models.Model):
	_name = "purchase.order.line"
	_inherit = ["purchase.order.line", "reference.uom.mixin"]
	uom_field_name = 'product_uom'
	qty_field_name = 'product_qty'

	qty_received_ref_uom = fields.Float(string='Ref. Received', compute='_compute_qty_received_billed_ref_uom')
	qty_invoiced_ref_uom = fields.Float(string='Ref. Billed', compute='_compute_qty_received_billed_ref_uom')

	@api.depends('qty_received', 'qty_invoiced')
	def _compute_qty_received_billed_ref_uom(self):
		for record in self:
			_, uom = record._get_product_and_uom()
			record.qty_received_ref_uom = uom._compute_quantity(record.qty_received, record.reference_uom, round=False)
			record.qty_invoiced_ref_uom = uom._compute_quantity(record.qty_invoiced, record.reference_uom, round=False)
