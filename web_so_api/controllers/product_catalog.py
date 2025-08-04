# -*- coding: utf-8 -*-
import json
from PIL.ImageChops import offset
from odoo import http
from odoo.http import request
import datetime
import logging
_logger = logging.getLogger(__name__)
from odoo import http
from odoo.http import request
import json


class CategoryController(http.Controller):

    @http.route('/api/create/category', type='json', auth='public', methods=['POST'], cors='*', csrf=False)
    def create_record(self, **kw):
        """Create a new record in the model"""
        args = {'success': False,
                'Arguments are not correct':False,
                }
        try:
            category = False
            category_dict = {}
            if 'category' in kw:
                category_dict.update({
                    'category': kw['category']
                })

            if 'ar_category' in kw:
                category_dict.update({
                    'ar_category': kw['ar_category']
                })
            if 'subcategory' in kw:
                category_dict.update({
                    'subcategory': kw['subcategory']
                })
            if 'ar_subcategory' in kw:
                category_dict.update({
                    'ar_subcategory': kw['ar_subcategory']
                })
            if 'createdate' in kw:
                category_dict.update({
                    'createdate': kw['createdate']
                })

            if 'updatedate' in kw:
                category_dict.update({
                    'updatedate': kw['updatedate']
                })

            if 'category' in kw:
                category = request.env['web.category'].sudo().search([('category', '=', kw['category'])],limit=1)
                if category:
                    args = {'success': True,
                            'category already exist': category.id,
                            }
                else:
                    category.sudo().create(category_dict)
                    args = {'success': True,
                            'category created Successfully': category.id,
                            }
            return args
        except Exception as e:
            return str(e)



    @http.route('/api/update/category', type='json', auth='public', methods=['POST'], cors='*', csrf=False)
    def update_record(self, **kw):
        """Create a new record in the model"""
        args = {'success': False,
                'Arguments are not correct': False,
                }
        try:
            category_dict = {}
            if 'category' in kw:
                category_dict.update({
                    'category': kw['category']
                })

            if 'ar_category' in kw:
                category_dict.update({
                    'ar_category': kw['ar_category']
                })
            if 'subcategory' in kw:
                category_dict.update({
                    'subcategory': kw['subcategory']
                })
            if 'ar_subcategory' in kw:
                category_dict.update({
                    'ar_subcategory': kw['ar_subcategory']
                })
            if 'createdate' in kw:
                category_dict.update({
                    'createdate': kw['createdate']
                })

            if 'updatedate' in kw:
                category_dict.update({
                    'updatedate': kw['updatedate']
                })

            if 'id' in kw:
                category = request.env['web.category'].sudo().search([('id', '=', kw['id'])],limit=1)
                if category:
                    category.sudo().write(category_dict)
                    args = {'success': True,
                            'Category updated Successfully': category.id,
                            }
                else:
                    args = {'success': False,
                            'Category not found': kw['category'],
                            }
            return args
        except Exception as e:
            return str(e)

    @http.route('/api/read/category',  auth='public', methods=['GET'], cors='*', csrf=False)
    def read_record(self, **kw):
        try:
            args = {'success': False,
                    'Arguments are not correct': False,
                    }
            category_list = []
            categorys = request.env['web.category'].sudo().search([('id','=',kw.get('id'))],limit=1)
            if categorys:
                for category in categorys:
                    category_list.append({
                        "category": category.category,
                        "ar_category": category.ar_category,
                        "subcategory": category.subcategory,
                        "ar_subcategory":category.ar_subcategory,
                        "createdate": category.create_date.date(),
                        "updatedate":category.write_date.date(),
                    })

                data = {
                    'category': category_list,
                }
            else:
                data = {'status': False, 'code': 'No category found'}
            data = json.dumps(data, default=str)
            return data
        except Exception as e:
            return str(e)

    @http.route('/api/get/all/category', auth='public', methods=['GET'], cors='*', csrf=False)
    def read_all_record(self, **kw):
        try:
            args = {'success': False,
                    'Arguments are not correct': False,
                    }
            category_list = []
            categorys = request.env['web.category'].sudo().search([])
            if categorys:
                for category in categorys:
                    category_list.append({
                        "id": category.id,
                        "category": category.category,
                        "ar_category": category.ar_category,
                        "subcategory": category.subcategory,
                        "ar_subcategory": category.ar_subcategory,
                        "createdate": category.create_date.date(),
                        "updatedate": category.write_date.date(),
                    })

                data = {
                    'category': category_list,
                }
            else:
                data = {'status': False, 'code': 'No category found'}
            data = json.dumps(data, default=str)
            return data
        except Exception as e:
            return str(e)

    @http.route('/api/delete/category', type='json', auth='public', methods=['POST'], cors='*', csrf=False)
    def delete_record(self, **kw):
        try:
            args = {'success': True,
                    'category not found':False,
                    }
            if 'id' in kw:
                category = request.env['web.category'].sudo().search([('id', '=', kw['id'])], limit=1)

                if category:
                    args = {'success': True,
                            'category deleted': category.id,
                            }
                    category.unlink()

            return args
        except Exception as e:
            return str(e)


class ProductController(http.Controller):

    @http.route('/api/create/catalog', type='json', auth='public', methods=['POST'], cors='*', csrf=False)
    def create_product_record(self, **kw):
        """Create a new record in the model"""
        args = {'success': False,
                'Arguments are not correct': False,
                }
        try:
            catalog_dict = {}
            if 'type' in kw:
                catalog_dict.update({
                    'type': kw['type']
                })


            if 'ar_type' in kw:
                catalog_dict.update({
                    'ar_type': kw['ar_type']
                })

            if 'title' in kw:
                catalog_dict.update({
                    'title': kw['title']
                })

            if 'ar_title' in kw:
                catalog_dict.update({
                    'ar_title': kw['ar_title']
                })

            if 'createdate' in kw:
                catalog_dict.update({
                    'createdate': kw['createdate']
                })

            if 'updatedate' in kw:
                catalog_dict.update({
                    'updatedate': kw['updatedate']
                })

            if 'title' in kw:
                catalog = request.env['product.catalog'].sudo().search([('title', '=', kw['title'])],limit=1)
                if catalog:
                    args = {'success': True,
                            'catalog already exist': catalog.id,
                            }
                else:
                    catalog.sudo().create(catalog_dict)
                    args = {'success': True,
                            'catalog created Successfully': catalog.id,
                            }
            return args
        except Exception as e:
            return str(e)

    @http.route('/api/update/catalog', type='json', auth='public', methods=['POST'], cors='*', csrf=False)
    def update_product_record(self, **kw):
        """Create a new record in the model"""
        try:
            catalog_dict = {}
            if 'type' in kw:
                catalog_dict.update({
                    'type': kw['type']
                })

            if 'ar_type' in kw:
                catalog_dict.update({
                    'ar_type': kw['ar_type']
                })

            if 'title' in kw:
                catalog_dict.update({
                    'title': kw['title']
                })

            if 'ar_title' in kw:
                catalog_dict.update({
                    'ar_title': kw['ar_title']
                })

            if 'createdate' in kw:
                catalog_dict.update({
                    'createdate': kw['createdate']
                })

            if 'updatedate' in kw:
                catalog_dict.update({
                    'updatedate': kw['updatedate']
                })

            if 'id' in kw:
                catalog = request.env['product.catalog'].sudo().search([('id', '=', kw['id'])],limit=1)
                if catalog:
                    catalog.sudo().write(catalog_dict)
                    args = {'success': True,
                            'catalog updated Successfully': catalog.id,
                            }
                else:
                    args = {'success': False,
                            'catalog not found': kw['catalog'],
                            }
            return args
        except Exception as e:
            return str(e)

    @http.route('/api/read/catalog',  auth='public', methods=['GET'], cors='*', csrf=False)
    def read_product_record(self, **kw):
        try:
            catalog_list = []
            catalogs = request.env['product.catalog'].sudo().search([('id','=',kw.get('id'))],limit=1)
            if catalogs:
                for catalog in catalogs:
                    catalog_list.append({
                        "type": catalog.type,
                        "ar_type": catalog.ar_type,
                        "title": catalog.title,
                        "ar_title": catalog.ar_title,
                        "createdate": catalog.create_date.date(),
                        "updatedate":catalog.write_date.date(),
                    })

                data = {
                    'catalogs': catalog_list,
                }
            else:
                data = {'status': False, 'code': 'No catalog found'}
            data = json.dumps(data, default=str)
            return data
        except Exception as e:
            return str(e)

    @http.route('/api/delete/catalog', type='json', auth='public', methods=['POST'], cors='*', csrf=False)
    def delete_product_record(self, **kw):
        try:
            args = {'success': True,
                    'catalog not found':False,
                    }
            if 'id' in kw:
                catalog = request.env['product.catalog'].sudo().search([('id', '=', kw['id'])], limit=1)

                if catalog:
                    args = {'success': True,
                            'catalog deleted': catalog.id,
                            }
                    catalog.unlink()

            return args
        except Exception as e:
            return str(e)

    @http.route('/api/get/all/catalog', auth='public', methods=['GET'], cors='*', csrf=False)
    def all_read_product_record(self, **kw):
        try:
            catalog_list = []
            catalogs = request.env['product.catalog'].sudo().search([])
            if catalogs:
                for catalog in catalogs:
                    catalog_list.append({
                        "id": catalog.id,
                        "type": catalog.type,
                        "ar_type": catalog.ar_type,
                        "title": catalog.title,
                        "ar_title": catalog.ar_title,
                        "createdate": catalog.create_date.date(),
                        "updatedate": catalog.write_date.date(),
                    })

                data = {
                    'catalogs': catalog_list,
                }
            else:
                data = {'status': False, 'code': 'No catalog found'}
            data = json.dumps(data, default=str)
            return data
        except Exception as e:
            return str(e)