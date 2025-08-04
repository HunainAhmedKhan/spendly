# -*- coding: utf-8 -*-

from odoo import models, fields, api


class ResPartnerInh(models.Model):
    _inherit = 'res.partner'

    def default_location(self):
        opt = self.env['stock.picking.type'].search([('code', '=', 'incoming'), ('default_location_dest_id.display_name', '=', 'WH/Stock')], limit=1)
        return opt.id

    picking_type_id = fields.Many2one('stock.picking.type', default=default_location, domain=[('code', '=', 'incoming')])


class PurchaseOrderInh(models.Model):
    _inherit = 'purchase.order'

    @api.onchange('partner_id')
    def onchange_vendor(self):
        if self.partner_id.picking_type_id:
            self.picking_type_id = self.partner_id.picking_type_id.id