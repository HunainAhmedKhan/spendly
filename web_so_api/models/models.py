# -*- coding: utf-8 -*-

from odoo import models, fields

class ProductCategoryInh(models.Model):
    _inherit = 'product.category'

    webName = fields.Char()
    webParent = fields.Char()


class ProductTemplateInh(models.Model):
    _inherit = 'product.template'

    is_api_sent = fields.Boolean(string="Is sent")
    arabic_name =fields.Char()
    image_urls =fields.Text("Image URL")
    arabicName=fields.Char()
    arabicDescription = fields.Char()
    webDescription = fields.Char()
    arabicCategory = fields.Char()
    webCategory = fields.Char()
    subCategory=fields.Char()
    arabicSubCategory=fields.Char()
    brand=fields.Char()
    ar_brand=fields.Char()
    material=fields.Char()
    ar_material=fields.Char()
    size=fields.Char()
    ar_size=fields.Char()
    unit=fields.Char()
    ar_unit=fields.Char()
    avalable_color=fields.Char()
    ar_color=fields.Char()
    flash_sale=fields.Integer(string="Flash Sale")
    discount_offer=fields.Integer(string="Discount Offer")
    ar_flash_sale=fields.Char()
    website_name=fields.Char()
