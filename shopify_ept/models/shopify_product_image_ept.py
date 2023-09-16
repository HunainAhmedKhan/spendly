# -*- coding: utf-8 -*-
# See LICENSE file for full copyright and licensing details.

import logging
from odoo import models, fields

_logger = logging.getLogger("Shopify Image")


class ShopifyProductImageEpt(models.Model):
    """
    For attaching images with shopify and odoo products.
    @author: Bhavesh Jadav  on Date 16-Dec-2019.
    """
    _name = "product.image.sp.gts"
    _description = "Shopify Product Image"
    _order = "sequence, create_date desc, id"

    image_id = fields.Many2one("common.product.image.sp.gts", ondelete="cascade")
    sp_image_id = fields.Char(string="Shopify Image ID", help="Id of image in Shopify.")
    shopify_variant_id = fields.Many2one("product.product.sp.gts")
    shopify_template_id = fields.Many2one("product.template.sp.gts")
    url = fields.Char(related="image_id.url", help="External URL of image")
    image = fields.Image(related="image_id.image")
    sequence = fields.Integer(help="Sequence of images.", index=True, default=10)
