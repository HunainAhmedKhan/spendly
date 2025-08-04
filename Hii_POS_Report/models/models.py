from odoo import fields, models



class PosConfig(models.Model):
    _inherit = 'pos.config'

    phone_number = fields.Char('Phone Number')
    add_english = fields.Char('English')
    add_arabic = fields.Char('Arabic')


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    arabic_name = fields.Char('New Title')

class PosSessions(models.Model):
   _inherit = 'pos.session'
   def _loader_params_product_product(self):
       result = super()._loader_params_product_product()
       result['search_params']['fields'].append('arabic_name')
       return result