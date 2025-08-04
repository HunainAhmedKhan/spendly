from odoo import models, fields, api


class ResPartner(models.Model):
    _inherit = 'res.partner'

    available_pos = fields.Boolean(string="Available In POS ?")


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    pos_limited_customer_available_pos = fields.Boolean(related='pos_config_id.limited_customer_available_pos', readonly=False)

    @api.onchange('pos_limited_customer_available_pos')
    def _onchange_hide_pos_all_product_load_background(self):
        if self.pos_limited_customer_available_pos:
            if self.pos_partner_load_background:
                self.pos_partner_load_background = False


class PosConfig(models.Model):
    _inherit = 'pos.config'

    limited_customer_available_pos = fields.Boolean(string='Available in POS customer')

    def get_limited_partners_loading(self):
        self.env.cr.execute("""
            WITH pm AS
            (
                     SELECT   partner_id,
                              Count(partner_id) order_count
                     FROM     pos_order
                     GROUP BY partner_id)
            SELECT    id
            FROM      res_partner AS partner
            LEFT JOIN pm
            ON        (
                                partner.id = pm.partner_id)
            WHERE (
                partner.available_pos = true
            )
            ORDER BY  COALESCE(pm.order_count, 0) DESC,
                      NAME limit %s;
        """, [str(self.limited_partners_amount)])
        result = self.env.cr.fetchall()
        return result


class POSSession(models.Model):
    _inherit = 'pos.session'

    def get_pos_ui_res_partner_by_params(self, custom_search_params):
        params = self._loader_params_res_partner()
        params['search_params'] = {**params['search_params'], **custom_search_params}
        partners = self.env['res.partner'].search_read(**params['search_params'])
        return partners

    def _loader_params_res_partner(self):
        return {
            'search_params': {
                'domain': [('available_pos', '=', True)],
                'fields': [
                    'name', 'street', 'city', 'state_id', 'country_id', 'vat', 'lang', 'phone', 'zip', 'mobile', 'email',
                    'barcode', 'write_date', 'property_account_position_id', 'property_product_pricelist',
                    'parent_name', 'available_pos'],
            },
        }

    def _get_pos_ui_res_partner(self, params):
        if not self.config_id.limited_partners_loading:
            return self.env['res.partner'].search_read(**params['search_params'])
        partner_ids = [res[0] for res in self.config_id.get_limited_partners_loading()]
        params['search_params']['domain'] = [('id', 'in', partner_ids)]
        return self.env['res.partner'].search_read(**params['search_params'])