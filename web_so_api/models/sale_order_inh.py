from odoo import models, fields


class SaleCategory(models.Model):
    _name = 'web.category'
    _description = 'Web Category'
    _rec_name = 'category'

    category = fields.Char(string='Category')
    ar_category = fields.Char(string='Arabic Category')
    subcategory = fields.Char(string='Sub Category')
    ar_subcategory = fields.Char(string='Arabic Sub Category')
    createdate = fields.Datetime(string='Created At')
    updatedate = fields.Datetime(string='Updated At')


class WebSubCategory(models.Model):
    _name = 'web.subcategory'
    _description = 'Web SubCategory'
    _rec_name = 'subcategory'

    categoryId = fields.Many2one('web.category',string='Category')
    subcategory = fields.Char(string='Sub Category')
    ar_subcategory = fields.Char(string='Arabic Sub Category')
    createdate = fields.Datetime(string='Created At')
    updatedate = fields.Datetime(string='Updated At')


class ProductCatalog(models.Model):
    _name = 'product.catalog'
    _description = 'Product Catalog'
    _rec_name = 'title'

    type = fields.Char(string='Type')
    ar_type = fields.Char(string='Ar Type')
    title = fields.Char(string='Title')
    ar_title = fields.Char(string='Arabic Title')
    createdate = fields.Datetime(string='Created At')
    updatedate = fields.Datetime(string='Updated At')
