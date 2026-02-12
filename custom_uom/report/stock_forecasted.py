from odoo import models


# class ReplenishmentReport(models.AbstractModel):
# 	_inherit = 'report.stock.report_product_product_replenishment'
#
# 	def _serialize_docs(self, docs, product_template_ids=False, product_variant_ids=False):
# 		res = super()._serialize_docs(docs, product_template_ids, product_variant_ids)
# 		product = self.env['product.product']
# 		products = product.browse(product_template_ids) or product.browse(product_variant_ids) or product.browse(res['product_variants'][:1]['id'])
# 		product_id = products[:1]
# 		if product_id.ref_uom_id:
# 			res['ref_uom'] = product_id.ref_uom_id.display_name
# 			for line in res['lines']:
# 				line['quantity_in_ref'] = product_id.uom_id._compute_quantity(line['quantity'], product_id.ref_uom_id, round=False)
# 		return res
