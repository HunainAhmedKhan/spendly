# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import UserError


class SaleOrderLineInh(models.Model):
    _inherit = 'sale.order.line'

    @api.onchange('barcode', 'product_id')
    def check_product_duplication(self):
        products = []
        for line in self.order_id.order_line:
            products.append(line.product_id.id)
        count = products.count(self.product_id.id)
        if count >= 2 and self.product_id.categ_id.name != 'Gas Division':
            barcode = self.product_id.barcode if self.product_id.barcode else ""
            raise UserError('Product (' + self.product_id.name + ') Barcode (' + barcode + ') Already Exists.')


class PurchaseOrderLineInh(models.Model):
    _inherit = 'purchase.order.line'

    @api.onchange('barcode','product_id')
    def check_product_duplication(self):
        products = []
        for line in self.order_id.order_line:
                products.append(line.product_id.id)
        count = products.count(self.product_id.id)
        if count >= 2 and self.product_id.categ_id.name != 'Gas Division':
            barcode = self.product_id.barcode if self.product_id.barcode else ""
            raise UserError('Product ('+ self.product_id.name + ') Barcode ('+ barcode +  ') Already Exists.')

class StockMoveInh(models.Model):
    _inherit = 'stock.move'

    @api.onchange('barcode','product_id')
    def check_product_duplication(self):
        products = []
        for line in self.picking_id.move_ids_without_package:
                products.append(line.product_id.id)
        count = products.count(self.product_id.id)
        if count >= 2 and self.product_id.categ_id.name != 'Gas Division':
            barcode = self.product_id.barcode if self.product_id.barcode else ""
            raise UserError('Product ('+ self.product_id.name + ') Barcode ('+ barcode +  ') Already Exists.')

class StockMoveLineInh(models.Model):
    _inherit = 'stock.move.line'

    @api.onchange('barcode','product_id')
    def check_product_duplication(self):
        products = []
        for line in self.picking_id.move_line_ids_without_package:
                products.append(line.product_id.id)
        count = products.count(self.product_id.id)
        if count >= 2 and self.product_id.categ_id.name != 'Gas Division':
            barcode = self.product_id.barcode if self.product_id.barcode else ""
            raise UserError('Product ('+ self.product_id.name + ') Barcode ('+ barcode +  ') Already Exists.')
