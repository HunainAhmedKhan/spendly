from odoo import api, models, fields

class PurchaseOrder(models.Model):
    _inherit = "sale.order"

    def action_confirm(self):
        print('abc')
        res = super().action_confirm()
        for line in self.order_line:
            for rec in line.move_ids:
                rec.barcode = line.barcode_scan
        return res

class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    def button_confirm(self):
        print('abc')
        res = super().button_confirm()
        for line in self.order_line:
            for rec in line.move_ids:
                rec.barcode = line.barcode_scan
        return res


class PurchaseOrderLines(models.Model):
    _inherit = "purchase.order.line"

    barcode_scan = fields.Char(string='Product Barcode', help="Here you can provide the barcode for the product")

    @api.onchange('barcode_scan')
    def _onchange_barcode_scan(self):
        print('purchase')
        product_rec = self.env['product.product']
        if self.barcode_scan:
            product = product_rec.search([('barcode', '=', self.barcode_scan)])
            self.product_id = product.id



# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
