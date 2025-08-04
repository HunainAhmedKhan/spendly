# -*- coding: utf-8 -*-

import time
from odoo import api, models
from dateutil.parser import parse
from odoo.exceptions import UserError
# import datetime
from odoo.fields import datetime


class ReportSalesperson(models.AbstractModel):
    _name = 'report.sales_report.report_salesperson'

    @api.model
    def _get_report_values(self, docids, data):
        model = self.env.context.get('active_model')
        docs = self.env[model].browse(self.env.context.get('active_id'))
        sales_records = []
        docs.date_from = datetime.combine(datetime.strptime(str(docs.date),'%Y-%m-%d').date(),datetime.min.time())
        docs.date_str = datetime.strptime(str(docs.date_from),"%Y-%m-%d %H:%M:%S").date().strftime("%d-%b-%y")
        docs.date_to = datetime.combine(datetime.strptime(str(docs.date),'%Y-%m-%d').date(),datetime.max.time())
        orderss = self.env['pos.order'].search(
            [('config_id', '=', docs.session_id.id), ('date_order', '>=', docs.date_from),
             ('date_order', '<=', docs.date_to)])
        orders = orderss.filtered(lambda field: field.state in ["invoiced","paid","done"])
        sessions = self.env['pos.session'].search([('config_id','=',docs.session_id.id),('start_at','>=',docs.date_from),('stop_at','<=',docs.date_to)])
        text = ''
        for session in sessions:
            text += session.name+'<br/>'
        docs.sessions = text
        payments = orders.mapped('payment_ids')
        docs.total_payment_amount_cash = 0.0
        docs.total_payment_amount_bank = 0.0
        docs.total_payment_amount_credit = 0.0
        cash_tax = 0
        bank_tax = 0
        crdit_tax = 0
        for order in payments:
            # for payment in order.statement_ids[0]:
            if order.payment_method_id.name == "Cash":
                docs.total_payment_amount_cash += order.amount
                # cash_tax += order.amount_tax
            if order.payment_method_id.name == "Bank Card":
                docs.total_payment_amount_bank += order.amount
                # bank_tax += order.amount_tax

            if order.payment_method_id.name == "Customer Account":
                docs.total_payment_amount_credit += order.amount
                # crdit_tax += order.amount_tax

        docs.cash_tax = docs.total_payment_amount_cash - ((docs.total_payment_amount_cash/105)*100)
        docs.bank_tax = docs.total_payment_amount_bank - ((docs.total_payment_amount_bank/105)*100)
        docs.crdit_tax = docs.total_payment_amount_credit - ((docs.total_payment_amount_credit/105)*100)
        docs.tax_amount = sum(orders.mapped('amount_tax'))
        # sales_records.append(tax_amount)
        docs.total_revenue = docs.total_payment_amount_cash + docs.total_payment_amount_bank + docs.total_payment_amount_credit
        # sales_records.append(total_revenue)

        # docargs = {
        #     'doc_ids': self.ids,
        #     'doc_model': model,
        #     'docs': docs,
        #     'time': time,
        #     'orders': sales_records,
        #     'sessions': sessions
        # }
        # return self.env['report'].render('sales_report.report_salesperson', docargs)
        return {
            'doc_ids': self.ids,
            'doc_model': model,
            'docs': docs,
            'time': time,
            'orders': sales_records,
            'sessions': sessions
        }
