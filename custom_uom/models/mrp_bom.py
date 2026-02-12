from odoo import api, fields, models


class MrpBom(models.Model):
	_name = "mrp.bom"
	_inherit = ["mrp.bom", "reference.uom.mixin"]
	uom_field_name = 'product_uom_id'
	qty_field_name = 'product_qty'


class MrpBomLine(models.Model):
	_name = "mrp.bom.line"
	_inherit = ["mrp.bom.line", "reference.uom.mixin"]
	uom_field_name = 'product_uom_id'
	qty_field_name = 'product_qty'


class MrpProduction(models.Model):
	_name = "mrp.production"
	_inherit = ["mrp.production", "reference.uom.mixin"]
	uom_field_name = 'product_uom_id'
	qty_field_name = 'product_qty'

	qty_producing_ref_uom = fields.Float(compute='_compute_qty_producing_ref_uom', inverse='_inverse_qty_producing_ref_uom')

	@api.depends('qty_producing')
	def _compute_qty_producing_ref_uom(self):
		for record in self:
			_, uom = record._get_product_and_uom()
			record.qty_producing_ref_uom = uom._compute_quantity(record.qty_producing, record.reference_uom, round=False)

	@api.onchange('qty_producing_ref_uom')
	def _inverse_qty_producing_ref_uom(self):
		for record in self:
			_, uom = record._get_product_and_uom()
			from_qty = record.qty_producing_ref_uom
			record.qty_producing = record.reference_uom._compute_quantity(from_qty, uom, round=False)
