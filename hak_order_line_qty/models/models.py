# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from collections import defaultdict
from odoo.exceptions import UserError
from string import digits


class StockQuantInh(models.Model):
    _inherit = 'pos.session'

    total_cash = fields.Monetary(string="Cash", compute='_compute_session_total', digits='Product Price', store=True,
                                 compute_sudo=True)
    total_bank = fields.Monetary(string="Bank", compute='_compute_price_unit', digits='Product Price', store=True,
                                 compute_sudo=True)

    @api.depends('total_payments_amount')
    def _compute_session_total(self):
        for rec in self:
            rec.total_cash = sum(self.env['pos.payment'].search([("session_id", '=', rec.id)]).filtered(
                lambda x: x.payment_method_id.journal_id.type == 'cash').mapped("amount"))
            rec.total_bank = sum(self.env['pos.payment'].search([("session_id", '=', rec.id)]).filtered(
                lambda x: x.payment_method_id.journal_id.type == 'bank').mapped("amount"))


class Partner(models.Model):
    _inherit = 'res.partner'

    categ_id = fields.Many2one("res.partner.category", string="Category")

    def show_un_paid_invoice(self):
        return {
            'name': _('Bills'),
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'tree,form',
            'domain': [('partner_id', '=', self.id), ('move_type', 'in', ['in_invoice', "in_refund"]),
                       ('amount_residual', '!=', 0)],
        }


class HaltForecastedReservation(models.Model):
    _inherit = 'stock.move'

    @api.ondelete(at_uninstall=False)
    def _unlink_if_draft_or_cancel(self):
        pass


class ProductTemplateInh(models.Model):
    _inherit = 'product.template'

    qty_bol = fields.Boolean()
    location_qty_1 = fields.Float(string="CVS", compute="compute_the_available_qty", store=True)
    location_qty_2 = fields.Float(string="SAA", compute="compute_the_available_qty", store=True)
    location_qty_3 = fields.Float(string="GHR", compute="compute_the_available_qty", store=True)
    location_qty_4 = fields.Float(string="SHQ", compute="compute_the_available_qty", store=True)
    location_qty_5 = fields.Float(string="WH", compute="compute_the_available_qty", store=True)
    location_qty_6 = fields.Float(string="STR", compute="compute_the_available_qty", store=True)

    @api.depends("qty_available")
    def compute_the_available_qty(self):
        for rec in self:
            rec.location_qty_1 = sum(self.env['stock.quant'].search(
                [("location_id.location_id.name", '=', 'CVS'), ("product_id.product_tmpl_id", '=', rec.id),
                 ("on_hand", '=', True)]).mapped("quantity"))

            rec.location_qty_3 = sum(self.env['stock.quant'].search(
                [("location_id.location_id.name", '=', 'GHR'), ("product_id.product_tmpl_id", '=', rec.id),
                 ("on_hand", '=', True)]).mapped("quantity"))

            rec.location_qty_4 = sum(self.env['stock.quant'].search(
                [("location_id.location_id.name", '=', 'SHQ'), ("product_id.product_tmpl_id", '=', rec.id),
                 ("on_hand", '=', True)]).mapped("quantity"))

            rec.location_qty_5 = sum(self.env['stock.quant'].search(
                [("location_id.location_id.name", '=', 'WH'), ("product_id.product_tmpl_id", '=', rec.id),
                 ("on_hand", '=', True)]).mapped("quantity"))

            rec.location_qty_6 = sum(self.env['stock.quant'].search(
                [("location_id.location_id.name", '=', 'TRD'), ("product_id.product_tmpl_id", '=', rec.id),
                 ("on_hand", '=', True)]).mapped("quantity"))

    def cal_available_qty(self):
        pro_obj = self.env['product.template'].search([("qty_bol",'=',False)],limit=2500)
        if pro_obj:
            for rec in pro_obj:
                rec.qty_bol=True
                rec.location_qty_1 = sum(self.env['stock.quant'].search(
                    [("location_id.location_id.name", '=', 'CVS'), ("product_id.product_tmpl_id", '=', rec.id),
                     ("on_hand", '=', True)]).mapped("quantity"))

                rec.location_qty_3 = sum(self.env['stock.quant'].search(
                    [("location_id.location_id.name", '=', 'GHR'), ("product_id.product_tmpl_id", '=', rec.id),
                     ("on_hand", '=', True)]).mapped("quantity"))

                rec.location_qty_4 = sum(self.env['stock.quant'].search(
                    [("location_id.location_id.name", '=', 'SHQ'), ("product_id.product_tmpl_id", '=', rec.id),
                     ("on_hand", '=', True)]).mapped("quantity"))

                rec.location_qty_5 = sum(self.env['stock.quant'].search(
                    [("location_id.location_id.name", '=', 'WH'), ("product_id.product_tmpl_id", '=', rec.id),
                     ("on_hand", '=', True)]).mapped("quantity"))

                rec.location_qty_6 = sum(self.env['stock.quant'].search(
                    [("location_id.location_id.name", '=', 'TRD'), ("product_id.product_tmpl_id", '=', rec.id),
                     ("on_hand", '=', True)]).mapped("quantity"))
        else:
            pro_obj = self.env['product.template'].search([("qty_bol", '=', True)])
            for rec in pro_obj:
                rec.qty_bol=False

class SaleOrderInh(models.Model):
    _inherit = 'sale.order'

    def _prepare_confirmation_values(self):
        return {
            'state': 'sale',
        }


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


class PurchaseOrderInh(models.Model):
    _inherit = 'purchase.order'

    def button_approve(self, force=False):
        # self = self.filtered(lambda order: order._approval_allowed())
        # self.write({'state': 'purchase', 'date_approve': self.date_order})
        # self.filtered(lambda p: p.company_id.po_lock == 'lock').write({'state': 'done'})
        # return {}
        rec = super().button_approve()
        self.write({'state': 'purchase', 'date_approve': self.date_order})
        return {}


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


class StockPickingInh(models.Model):
    _inherit = 'stock.picking'

    scheduled_date = fields.Datetime(
        'Scheduled Date', compute='_compute_scheduled_date', inverse='_set_scheduled_date', store=True,
        index=True, default=fields.Datetime.now, tracking=True,
        help="Scheduled time for the first part of the shipment to be processed. Setting manually a value here would set it as expected date for all the stock moves.")

    date_deadline = fields.Datetime(
        "Deadline",
        help="Date Promise to the customer on the top level document (SO/PO)")
