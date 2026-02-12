from odoo import api, fields, models


class ReferenceUoMMixin(models.AbstractModel):
	_name = 'reference.uom.mixin'
	_description = 'UoM Mixin'
	product_field = 'product_id'
	uom_field_name = None
	qty_field_name = None

	reference_uom = fields.Many2one('uom.uom', compute='_compute_reference_uom', string='Ref. UoM')
	qty_in_reference_uom = fields.Float(compute='_compute_qty_in_reference_uom', inverse='_inverse_qty_in_reference_uom', string='Ref. Quantity')

	@api.depends(lambda self: [self.product_field])
	def _compute_reference_uom(self):
		for record in self:
			product, uom = record._get_product_and_uom()
			record.reference_uom = product.ref_uom_id and product.ref_uom_id.id or uom.id

	@api.depends(lambda self: [self.qty_field_name])
	def _compute_qty_in_reference_uom(self):
		for record in self:
			_, uom = record._get_product_and_uom()
			from_qty = getattr(record, record.qty_field_name)
			record.qty_in_reference_uom = uom._compute_quantity(from_qty, record.reference_uom, round=False)

	@api.onchange('qty_in_reference_uom')
	def _inverse_qty_in_reference_uom(self):
		for record in self:
			_, uom = record._get_product_and_uom()
			from_qty = record.qty_in_reference_uom
			setattr(record, record.qty_field_name, record.reference_uom._compute_quantity(from_qty, uom, round=False))

	def _get_product_and_uom(self):
		self.ensure_one()
		product = getattr(self, self.product_field)
		uom = getattr(self, self.uom_field_name, product['uom_id'])
		return product, uom
