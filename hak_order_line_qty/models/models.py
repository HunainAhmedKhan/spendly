
from odoo import models, fields, api, _
from collections import defaultdict
from odoo.exceptions import UserError
from string import digits


class SaleOrderLineInh(models.Model):
    _inherit = 'sale.order.line'

    number = fields.Integer(compute='_compute_get_number')

    @api.depends('order_id')
    def _compute_get_number(self):
        for order in self.mapped('order_id'):
            number = 1
            for line in order.order_line:
                line.number = number
                number += 1

class PurchaseOrderLineInh(models.Model):
    _inherit = 'purchase.order.line'

    number = fields.Integer(compute='_compute_get_number')

    @api.depends('order_id')
    def _compute_get_number(self):
        for order in self.mapped('order_id'):
            number = 1
            for line in order.order_line:
                line.number = number
                number += 1


class StockMoveInh(models.Model):
    _inherit = 'stock.move'

    number = fields.Integer(string="S.No", compute="_compute_get_number")
    unit_price = fields.Float(string="Unit Price", related="product_id.list_price")
    src_qty = fields.Float(string="Source Qty", compute='_compute_the_src_qty')

    @api.depends("product_id")
    def _compute_the_src_qty(self):
        for i in self:
            records = self.env['stock.quant'].search(
                [('product_id', '=', i.product_id.id), ('location_id.usage', '=', 'internal'),
                 ('location_id', '=', i.location_id.id)], limit=1)
            i.src_qty = records.quantity

    def _compute_get_number(self):
        for order in self.mapped('picking_id'):
            number = 1
            for line in order.move_ids_without_package:
                line.number = number
                number += 1

    def default_get(self, fields_list):
        res = super(StockMoveInh, self).default_get(fields_list)
        number = 0
        picking = self.picking_id
        for line in picking.move_ids_without_package:
            line.number = number
            number += 1

        return res


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    number = fields.Integer(string='S.No', compute='_compute_serial_number', store=True)

    @api.onchange("product_id")
    def _onchange_serial_number(self):
        for order in self.mapped('move_id'):
            number = 0
            for line in order.invoice_line_ids:
                if line.product_id:
                    line.number = number
                    number += 1

    @api.depends('move_id')
    def _compute_serial_number(self):
        for order in self.mapped('move_id'):
            number = 1
            for line in order.invoice_line_ids:
                line.number = number
                number += 1
