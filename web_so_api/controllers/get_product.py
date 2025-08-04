# -*- coding: utf-8 -*-
import json

from PIL.ImageChops import offset

from odoo import http
from odoo.http import request
import datetime
import logging
_logger = logging.getLogger(__name__)

class WebSoApi(http.Controller):

    @http.route('/get_specific_product', auth='public', methods=['GET'], cors='*', csrf=False)
    def get_specific_product(self, **kw):
        try:
            _logger.info(kw)
            search_filter = []
            if 'id' in kw:
                search_filter.append(('id', '=', kw['id']))
            if 'barcode' in kw:
                search_filter.append(('barcode', 'ilike', kw['barcode']))
            if 'website_name' in kw:
                search_filter.append(('website_name', 'ilike', kw['website_name']))
            if 'flash_sale' in kw:
                search_filter.append(('flash_sale', '!=', 0))
            if 'discount_offer' in kw:
                search_filter.append(('discount_offer', '!=',0))

            product = request.env['product.template'].sudo().search(search_filter, limit=1)
            if product:
                product_list = {
                    'id': product.id,
                    'createdAt': product.create_date.strftime("%Y-%m-%d"),
                    'updatedAt': product.write_date.strftime("%Y-%m-%d"),
                    'webCategory': product.webCategory,
                    'status': True,
                    'image_urls':product.image_urls,
                    'website_name': product.website_name,
                    'webDescription': str(product.webDescription) if product.webDescription else "",
                    'price': product.list_price,
                    'barcode': product.barcode,
                    'arabicName': product.arabicName if product.arabicName else "",
                    'arabicDescription': product.arabicDescription if product.arabicDescription else "",
                    'arabicCategory': product.arabicCategory if product.arabicCategory else "",
                    'subCategory': product.subCategory if product.subCategory else "",
                    'arabicSubCategory': product.arabicSubCategory if product.arabicSubCategory else "",
                    'uom': product.uom_id.name,
                    'qty_onhand': product.qty_available,
                    'tax': product.taxes_id.mapped('display_name'),
                     'brand':product.brand,
                     'ar_brand':product.ar_brand,
                     'material':product.material,
                     'ar_material':product.ar_material,
                     'size':product.size,
                     'ar_size':product.ar_size,
                     'unit':product.unit,
                     'ar_unit':product.ar_unit,
                     'avalable_color':product.avalable_color,
                     'ar_color':product.ar_color,
                     'flash_sale':product.flash_sale,
                     'ar_flash_sale':product.ar_flash_sale,
                     'discount_offer':product.discount_offer,
                }
                data = json.dumps(product_list)
                return data
            else:
                data = json.dumps({'status': False, 'code': 'No product found'})
                return data
        except Exception as e:
            return str(e)

    @http.route('/get_products', auth='public', methods=['GET'], cors='*', csrf=False)
    def get_products(self, **kw):
        try:
            product_data={}
            product_list = []
            final_list=[]
            domain = []
            page = offset = None
            limit = 1000
            domain = []

            if "website_name" in kw:
                domain.extend([('website_name', 'ilike', kw.get('website_name'))])
            if "arabicName" in kw:
                domain.extend([('arabicName', 'ilike', kw.get('arabicName'))])
            if "webCategory" in kw:
                domain.extend([('webCategory', '=', kw.get('webCategory'))])
            if "arabicCategory" in kw:
                domain.extend([('arabicCategory', '=', kw.get('arabicCategory'))])
            if "subCategory" in kw:
                domain.extend([('subCategory', '=', kw.get('subCategory'))])
            if "arabicSubCategory" in kw:
                domain.extend([('arabicSubCategory', '=', kw.get('arabicSubCategory'))])
            if "barcode" in kw:
                domain.extend([('barcode', 'ilike', kw.get('barcode'))])
            if "flash_sale" in kw:
                domain.extend([('flash_sale', '!=',0)])
            if "discount_offer" in kw:
                domain.extend([('discount_offer', '!=',0)])
            if "brand" in kw:
                domain.extend([('brand', '=',kw.get('brand'))])
            if "min_price" and "max_price" in kw:
                domain.extend([('list_price', '>=',kw.get('min_price')),('list_price', '<=',kw.get('max_price'))])

            if kw.get('limit'):
                limit = int(kw.get('limit'))
            if kw.get('page'):
                page = int(kw.get('page'))
            if page:
                offset = (page * limit) - limit

            products = request.env['product.template'].sudo().search(domain, offset=offset,limit=limit)
            products_count = request.env['product.template'].sudo().search_count([])
            if products:
                for product in products:
                    product_list.append({
                        'id': product.id,
                        'createdAt': product.create_date.date(),
                        'updatedAt': product.write_date.date(),
                        'webCategory': product.webCategory,
                        'website_name': product.website_name,
                        'image_urls':product.image_urls,
                        'webDescription': str(product.webDescription) if product.webDescription else "",
                        'arabicName': product.arabicName if product.arabicName else "",
                        'arabicDescription': product.arabicDescription if product.arabicDescription else "",
                        'arabicCategory': product.arabicCategory if product.arabicCategory else "",
                        'subCategory': product.subCategory if product.subCategory else "",
                        'arabicSubCategory': product.arabicSubCategory if product.arabicSubCategory else "",
                        'uom': product.uom_id.name,
                        'price': product.list_price,
                        'barcode': product.barcode,
                        'qty_onhand': product.qty_available,
                        'tax': product.taxes_id.mapped('display_name'),
                        'brand':product.brand,
                         'ar_brand':product.ar_brand,
                         'material':product.material,
                         'ar_material':product.ar_material,
                         'size':product.size,
                         'ar_size':product.ar_size,
                         'unit':product.unit,
                         'ar_unit':product.ar_unit,
                         'avalable_color':product.avalable_color,
                         'ar_color':product.ar_color,
                         'flash_sale':product.flash_sale,
                         'ar_flash_sale':product.ar_flash_sale,
                         'discount_offer':product.discount_offer,
                    })

                data = {
                    'products': product_list,
                    'page': page if page else 1,
                    'limit': limit,
                    'pages': (products_count/limit) if limit else 1,
                    'count': products_count,
                }
            else:
                data ={'status': False, 'code': 'No product found'}
            data = json.dumps(data, default=str)
            return data
        except Exception as e:
            return str(e)

    @http.route('/get_products_by_ids', auth='public', methods=['GET'], cors='*', csrf=False)
    def get_products_by_ids(self, **kw):
        try:
            product_list = []
            page = offset = None
            limit = 1000
            data_list = [int(x.strip()) for x in kw.get('ids').split(",")]

            domain = [('id', 'in', data_list)]

            if kw.get('limit'):
                limit = int(kw.get('limit'))
            if kw.get('page'):
                page = int(kw.get('page'))
            if page:
                offset = (page * limit) - limit
            print(domain)
            products = request.env['product.template'].sudo().search(domain, offset=offset, limit=limit)
            products_count = request.env['product.template'].sudo().search_count([])
            if products:
                for product in products:
                    product_list.append({
                        'id': product.id,
                        'createdAt': product.create_date.date(),
                        'updatedAt': product.write_date.date(),
                        'webCategory': product.webCategory,
                        'website_name': product.website_name,
                        'image_urls': product.image_urls,
                        'webDescription': str(product.webDescription) if product.webDescription else "",
                        'arabicName': product.arabicName if product.arabicName else "",
                        'arabicDescription': product.arabicDescription if product.arabicDescription else "",
                        'arabicCategory': product.arabicCategory if product.arabicCategory else "",
                        'subCategory': product.subCategory if product.subCategory else "",
                        'arabicSubCategory': product.arabicSubCategory if product.arabicSubCategory else "",
                        'uom': product.uom_id.name,
                        'price': product.list_price,
                        'barcode': product.barcode,
                        'qty_onhand': product.qty_available,
                        'tax': product.taxes_id.mapped('display_name'),
                        'brand': product.brand,
                        'ar_brand': product.ar_brand,
                        'material': product.material,
                        'ar_material': product.ar_material,
                        'size': product.size,
                        'ar_size': product.ar_size,
                        'unit': product.unit,
                        'ar_unit': product.ar_unit,
                        'avalable_color': product.avalable_color,
                        'ar_color': product.ar_color,
                        'flash_sale':product.flash_sale,
                         'ar_flash_sale':product.ar_flash_sale,
                         'discount_offer':product.discount_offer,
                    })

                data = {
                    'products': product_list,
                    'page': page if page else 1,
                    'limit': limit,
                    'pages': (products_count / limit) if limit else 1,
                    'count': products_count,
                }
            else:
                data = {'status': False, 'code': 'No product found'}
            data = json.dumps(data, default=str)
            return data
        except Exception as e:
            return str(e)
