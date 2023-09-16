# -*- coding: utf-8 -*-
# See LICENSE file for full copyright and licensing details.

from odoo import fields, models
import odoo


class SaleReport(models.Model):
    _inherit = "sale.report"

    instance_id = fields.Many2one("instance.sp.gts", "Shopify Instance", copy=False, readonly=True)

    def _query(self, with_clause='', fields={}, groupby='', from_clause=''):
        """ Inherit the query here to add the shopify instance field for group by.
            @author: Haresh Mori @Emipro Technologies Pvt. Ltd on date 29 September 2020 .
            Task_id: 167120
        """
        fields['instance_id'] = ", s.instance_id as instance_id"
        groupby += ', s.instance_id'
        return super(SaleReport, self)._query(with_clause, fields, groupby, from_clause)

    def shopify_sale_report(self):
        """ Base on the odoo version it return the action.
            @author: Haresh Mori @Emipro Technologies Pvt. Ltd on date 29 September 2020 .
            Task_id: 167120
        """
        version_info = odoo.service.common.exp_version()
        if version_info.get('server_version') == '15.0':
            action = self.env.ref('shopify_ept.shopify_action_order_report_all').sudo().read()[0]
        else:
            action = self.env.ref('shopify_ept.shopify_sale_report_action_dashboard').sudo().read()[0]

        return action
