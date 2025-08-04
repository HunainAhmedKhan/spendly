# -*- coding: utf-8 -*-

from odoo import api, fields, models


class SalespersonWizard(models.TransientModel):
    _name = "salesperson.wizard"
    _description = "Salesperson wizard"
    
    session_id = fields.Many2one('pos.config', string='Pos Shop',required=True)
    date_from = fields.Datetime(string='Start Date')
    date = fields.Date(required=True)
    date_to = fields.Datetime(string='End Date')
    total_payment_amount_cash = fields.Float('TotaL Amount Cash')
    total_payment_amount_bank = fields.Float('TotaL Amount Bank')
    total_payment_amount_credit = fields.Float('TotaL Amount credit')
    tax_amount = fields.Float('TotaL Amount')
    total_revenue = fields.Float('TotaL Revenue')
    sessions = fields.Text()
    cash_tax = fields.Float()
    bank_tax = fields.Float()
    crdit_tax = fields.Float()
    date_str = fields.Char()

    # @api.model
    # def default_get(self, fields):
    #     rec = super(SalespersonWizard, self).default_get(fields)
    #     if self.env.user.pos_sessions:
    #         rec['session_id'] = self.env.user.pos_sessions[0].id
    #     return rec

    def check_report(self):
        data = {}
        data['form'] = self.read(['session_id', 'date_from', 'date_to','date', 'total_payment_amount_cash',
                                  'total_payment_amount_bank','total_payment_amount_credit','tax_amount','total_revenue'])[0]
        return self._print_report(data)

    def _print_report(self, data):
        data['form'].update(self.read(['session_id', 'date_from', 'date_to','total_payment_amount_cash',
                                       'total_payment_amount_bank','total_payment_amount_credit','tax_amount','total_revenue'])[0])
        return self.env.ref('sales_report.action_report_salesperson').report_action(self, data=data, config=False)
        # return self.env['report'].get_action(self, 'sales_report.report_salesperson', data=data)
