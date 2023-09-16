# -*- coding: utf-8 -*-
# See LICENSE file for full copyright and licensing details.

from odoo import models


class DataQueueMixinEpt(models.AbstractModel):
    """ Mixin class for delete unused data queue from database."""
    _inherit = "data.queue.mixin.sp.gts"

    def delete_data_queue_ept(self, queue_data=False, is_delete_queue=False):
        """
        This method will delete completed data queues from database.
        """
        if not queue_data:
            queue_data = []
        queue_data += ["product_data_queue_sp_gts", "sp_order_common_log_book_id",
                       "customer_data_queue_sp_gts","export_stock_queue_sp_gts"]
        return super(DataQueueMixinEpt, self).delete_data_queue_ept(queue_data, is_delete_queue)
