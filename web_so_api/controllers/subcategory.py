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

    @http.route('/api/create/subcategory', type='json', auth='public', methods=['POST'], cors='*', csrf=False)
    def create_record(self, **kw):
        """Create a new record in the model"""
        args = {'success': False,
                'Arguments are not correct':False,
                }
        try:
            category = False
            category_dict = {}
            if 'categoryId' in kw:
                category_dict.update({
                    'categoryId': kw['categoryId']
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

            if 'subcategory' in kw:
                category = request.env['web.subcategory'].sudo().search([('subcategory', '=', kw['subcategory'])],limit=1)
                if category:
                    args = {'success': True,
                            'Subcategory already exist': category.id,
                            }
                else:
                    category.sudo().create(category_dict)
                    args = {'success': True,
                            'Subcategory created Successfully': category.id,
                            }
            return args
        except Exception as e:
            return str(e)



    @http.route('/api/update/subcategory', type='json', auth='public', methods=['POST'], cors='*', csrf=False)
    def update_record(self, **kw):
        """Create a new record in the model"""
        args = {'success': False,
                'Arguments are not correct': False,
                }
        try:
            category_dict = {}
            if 'categoryId' in kw:
                category_dict.update({
                    'categoryId': kw['categoryId']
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
                category = request.env['web.subcategory'].sudo().search([('id', '=', kw['id'])],limit=1)
                if category:
                    category.sudo().write(category_dict)
                    args = {'success': True,
                            'Subcategory updated Successfully': category.id,
                            }
                else:
                    args = {'success': False,
                            'Subcategory not found': kw['category'],
                            }
            return args
        except Exception as e:
            return str(e)

    @http.route('/api/read/subcategory',  auth='public', methods=['GET'], cors='*', csrf=False)
    def read_record(self, **kw):
        try:
            print(kw,kw.get('categoryId'))
            args = {'success': False,
                    'Arguments are not correct': False,
                    }
            category_list = []
            categorys = request.env['web.subcategory'].sudo().search([('id', '=', kw.get('id'))], limit=1)
            if 'categoryId' in kw:
                categorys = request.env['web.subcategory'].sudo().search([('categoryId','=',int(kw.get('categoryId')))])
            if categorys:
                for category in categorys:
                    category_list.append({
                        "categoryId": category.categoryId.id,
                        "subcategory": category.subcategory,
                        "ar_subcategory":category.ar_subcategory,
                        "createdate":category.create_date.date(),
                        "updatedate":category.write_date.date(),
                    })

                data = {
                    'subcategory': category_list,
                }
            else:
                data = {'status': False, 'code': 'No Subcategory found'}
            data = json.dumps(data, default=str)
            return data
        except Exception as e:
            return str(e)



    @http.route('/api/get/all/subcategory', auth='public', methods=['GET'], cors='*', csrf=False)
    def read_all_record(self, **kw):
        try:
            args = {'success': False,
                    'Arguments are not correct': False,
                    }
            category_list = []
            categorys = request.env['web.subcategory'].sudo().search([])
            if categorys:
                for category in categorys:
                    category_list.append({
                        "id": category.id,
                        "categoryId": category.categoryId.id,
                        "subcategory": category.subcategory,
                        "ar_subcategory": category.ar_subcategory,
                        "createdate": category.create_date.date(),
                        "updatedate": category.write_date.date(),
                    })

                data = {
                    'subcategory': category_list,
                }
            else:
                data = {'status': False, 'code': 'No Subcategory found'}
            data = json.dumps(data, default=str)
            return data
        except Exception as e:
            return str(e)

    @http.route('/api/delete/subcategory', type='json', auth='public', methods=['POST'], cors='*', csrf=False)
    def delete_record(self, **kw):
        try:
            args = {'success': True,
                    'category not found':False,
                    }
            if 'id' in kw:
                category = request.env['web.subcategory'].sudo().search([('id', '=', kw['id'])], limit=1)

                if category:
                    args = {'success': True,
                            'category deleted': category.id,
                            }
                    category.unlink()

            return args
        except Exception as e:
            return str(e)
