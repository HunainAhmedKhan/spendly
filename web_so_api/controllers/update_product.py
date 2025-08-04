# -*- coding: utf-8 -*-
import json

from PIL.ImageChops import offset

from odoo import http
from odoo.http import request
import datetime
import logging
_logger = logging.getLogger(__name__)

class WebSoApi(http.Controller):

    @http.route('/update/product', type='json', methods=['POST'], auth="public", cors='*', csrf=False)
    def update_product(self, **kw):
        _logger.info(kw)
        try:
            product = False
            product_dict = {}
            if 'id' in kw:
                product = request.env['product.template'].sudo().search([('id', '=', kw['id'])])
            if not product:
                args = {
                        'Product not found': False,
                        'msg': 'Could not found product.'
                        }
                return args
            if 'barcode' in kw:
                product_dict.update({
                    'barcode': kw['barcode']
                })
            if 'website_name' in kw:
                product_dict.update({
                    'website_name': kw['website_name']
                })
            if 'sale_price' in kw:
                product_dict.update({
                    'list_price': kw['sale_price']
                })
            if 'cost_price' in kw:
                product_dict.update({
                    'standard_price': kw['cost_price']
                })
            if 'webDescription' in kw:
                product_dict.update({
                    'webDescription': kw['webDescription']
                })
            if 'image_urls' in kw:
                product_dict.update({
                    'image_urls': kw['image_urls']
                })
            if 'arabicCategory' in kw:
                product_dict.update({
                    'arabicCategory': kw['arabicCategory']
                })
            if 'arabicDescription' in kw:
                product_dict.update({
                    'arabicDescription': kw['arabicDescription']
                })
            if 'arabicName' in kw:
                product_dict.update({
                    'arabicName': kw['arabicName']
                })

            if 'subCategory' in kw:
                product_dict.update({
                    'subCategory': kw['subCategory']
                })

            if 'arabicSubCategory' in kw:
                product_dict.update({
                    'arabicSubCategory': kw['arabicSubCategory']
                })
            if 'brand' in kw:
                product_dict.update({
                    'brand': kw['brand']
                })
            if 'ar_brand' in kw:
                product_dict.update({
                    'ar_brand': kw['ar_brand']
                })
            if 'material' in kw:
                product_dict.update({
                    'material': kw['material']
                })
            if 'ar_material' in kw:
                product_dict.update({
                    'ar_material': kw['ar_material']
                })
            if 'size' in kw:
                product_dict.update({
                    'size': kw['size']
                })
            if 'ar_size' in kw:
                product_dict.update({
                    'ar_size': kw['ar_size']
                })
            if 'unit' in kw:
                product_dict.update({
                    'unit': kw['unit']
                })
            if 'ar_unit' in kw:
                product_dict.update({
                    'ar_unit': kw['ar_unit']
                })
            if 'avalable_color' in kw:
                product_dict.update({
                    'avalable_color': kw['avalable_color']
                })

            if 'ar_color' in kw:
                product_dict.update({
                    'ar_color': kw['ar_color']
                })
            if 'flash_sale' in kw:
                product_dict.update({
                    'flash_sale': kw['flash_sale']
                })

            if 'discount_offer' in kw:
                product_dict.update({
                    'discount_offer': kw['discount_offer']
                })
            
            if 'webCategory' in kw:
                product_dict.update({
                    'webCategory': kw['webCategory']
                })

            product = request.env['product.template'].sudo().search([('id', '=', kw['id'])])
            product.sudo().write(product_dict)
            args = {'success': True,
                    'Product updated Successfully': product.id,
                    }
            return args
        except Exception as e:
            return str(e)
