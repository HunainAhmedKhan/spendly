# -*- coding: utf-8 -*-
# See LICENSE file for full copyright and licensing details.
from odoo import models, fields, api


class ShopifyCustomerDataQueueEpt(models.Model):
    """ This model is used to handle the customer data queue."""
    _name = "customer.data.queue.sp.gts"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "Shopify Synced Customer Data"

    name = fields.Char(size=120, readonly=True)
    instance_id = fields.Many2one("instance.sp.gts", string="Instance")
    state = fields.Selection([("draft", "Draft"), ("partially_completed", "Partially Completed"),
                              ("completed", "Completed"), ("failed", "Failed")], compute="_compute_queue_state",
                             default="draft", store=True, tracking=True)
    synced_customer_queue_line_ids = fields.One2many("customer.data.queue.line.sp.gts",
                                                     "customer_synced_queue_id", "Customers")
    record_count_total = fields.Integer(string="Total Records Count",
                                        compute="_compute_total_record_count")
    draft_state_count = fields.Integer(compute="_compute_total_record_count")
    fail_state_count = fields.Integer(compute="_compute_total_record_count")
    done_state_count = fields.Integer(compute="_compute_total_record_count")
    cancel_state_count = fields.Integer(compute="_compute_total_record_count")
    log_record_id = fields.Many2one("common.log.book.sp.gts", string="Log Book",
                                         help="""Related Log book which has all logs for current queue.""")
    log_lines_ids = fields.One2many(related="log_record_id.log_lines")
    record_created_by = fields.Selection([("webhook", "From Webhook"), ("import_process", "From Import Process")])
    is_processed_queue = fields.Boolean("Is Processing Queue", default=False)
    sp_rn_status = fields.Char(default="Running...")
    action_required = fields.Boolean(default=False)
    sp_queue_processed_count = fields.Integer(help="It is used for know, how many time queue is processed.")

    @api.depends("synced_customer_queue_line_ids.state")
    def _compute_total_record_count(self):
        """
        This method used to count records of queue line base on the queue state.
        It displays the count records in the form view of the queue.
        :author: Angel Patel @Emipro Technologies Pvt.Ltd on date 02/11/2019.
        :Task ID: 157065
        """
        for record in self:
            queue_lines = record.synced_customer_queue_line_ids
            record.record_count_total = len(queue_lines)
            record.draft_state_count = len(queue_lines.filtered(lambda x: x.state == "draft"))
            record.done_state_count = len(queue_lines.filtered(lambda x: x.state == "done"))
            record.fail_state_count = len(queue_lines.filtered(lambda x: x.state == "failed"))
            record.cancel_state_count = len(queue_lines.filtered(lambda x: x.state == "cancel"))

    @api.depends("synced_customer_queue_line_ids.state")
    def _compute_queue_state(self):
        """
        This method is used to set the queue state base on the computes state from different states of queue lines.
        @author: Haresh Mori on Date 25-Dec-2019.
        """
        for record in self:
            if record.record_count_total == record.done_state_count + record.cancel_state_count:
                record.state = "completed"
            elif record.draft_state_count == record.record_count_total:
                record.state = "draft"
            elif record.record_count_total == record.fail_state_count:
                record.state = "failed"
            else:
                record.state = "partially_completed"

    @api.model
    def create(self, vals):
        """
        This method used to create a sequence of customer queue.
        @author: Angel Patel @Emipro Technologies Pvt. Ltd on date 25/10/2019.
        :Task ID: 157065
        """
        seq = self.env["ir.sequence"].next_by_code("customer.data.queue.sp.gts") or "/"
        vals.update({"name": seq or ""})
        return super(ShopifyCustomerDataQueueEpt, self).create(vals)

    @api.model
    def create_customer_queue(self, instance, record_created_by):
        """
        This method used to create a customer queue.
        :param instance: Record of instance
        :param record_created_by: (webhook, import_process)It is used to identify which process created the
        queue record.
        @author: Angel Patel @Emipro Technologies Pvt. Ltd on date 08/1/2020.
        """
        customer_queue_vals = {
            "instance_id": instance and instance.id or False,
            "record_created_by": record_created_by
        }
        return self.create(customer_queue_vals)

    @api.model
    def retrieve_dashboard(self, *args, **kwargs):
        dashboard = self.env['queue.line.dashboard']
        return dashboard.get_data(table='customer.data.queue.line.sp.gts')
