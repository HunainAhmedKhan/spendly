# -*- coding: utf-8 -*-
# See LICENSE file for full copyright and licensing details.
from odoo import models, fields


class ShopifyPaymentReportEpt(models.Model):
    _name = "payout.account.config.sp.gts"
    _description = "Shopify Account Configurations"

    # Shopify Payout Report
    instance_id = fields.Many2one('instance.sp.gts', string="Instance")
    account_id = fields.Many2one('account.account', string="Account",
                                 help="The account used for this invoice.")
    transaction_type = fields.Selection(
        [('charge', 'Charge'), ('refund', 'Refund'), ('dispute', 'Dispute'),
         ('reserve', 'Reserve'), ('adjustment', 'Adjustment'), ('credit', 'Credit'),
         ('debit', 'Debit'), ('payout', 'Payout'), ('payout_failure', 'Payout Failure'),
         ('payout_cancellation', 'Payout Cancellation'), ('fees', 'Fees'), ('payment_refund','Payment Refund')],
        help="The type of the balance transaction", string="Balance Transaction Type")
