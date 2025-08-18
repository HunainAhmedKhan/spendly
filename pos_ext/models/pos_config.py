# -*- coding: utf-8 -*-
from odoo import models, api


class PosConfig(models.Model):
    _inherit = 'pos.config'



    @api.constrains('payment_method_ids')
    def _check_payment_method_ids_journal(self):
        pass
