from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    product_uom_category_id = fields.Many2one(related='uom_id.relative_uom_id', string='Product UoM')
    product_uom_po_category_id = fields.Many2one(related='uom_id.relative_uom_id', string='purchase UoM')
    ref_uom_id = fields.Many2one('uom.uom', string='Reference UoM', default=lambda self: self.uom_id.id,
                                 domain="[('relative_uom_id', '=', uom_id)]")
