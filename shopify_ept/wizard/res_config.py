# -*- coding: utf-8 -*-
# See LICENSE file for full copyright and licensing details.
import os
import zipfile
from odoo import models, fields, api, _, SUPERUSER_ID
from odoo.exceptions import UserError
from odoo.addons.website.tools import get_video_embed_code
from .. import shopify


class ShopifyInstanceConfig(models.TransientModel):
    _name = "res.config.instance.sp"
    _description = "Shopify Instance Configuration"

    name = fields.Char(help="Any User friendly name to identify the Shopify store")
    api_key = fields.Char("API Key", required=True, help="Shopify API Key. You can find "
                                                                 "it under Shopify store control "
                                                                 "panel.")
    sp_password = fields.Char("Password", required=True, help="Shopify API Password. You can "
                                                                   "find it under Shopify store control panel")
    shared_secret = fields.Char("Secret Key", required=True, help="Shopify API Shared Secret. You can find it "
                                                                          "under Shopify store control panel")
    host_sp = fields.Char("Host", required=True,
                               help="Add your shopify store URL, for example, https://my-shopify-store.myshopify.com")
    company_id_sp = fields.Many2one("res.company", string="Instance Company",
                                         help="Orders and Invoices will be generated of this company.")

    shopify_instance_video_url = fields.Char('Instance Video URL',
                                             default='https://www.youtube.com/watch?v=kWmHTIujBmQ&list=PLZGehiXauylZAowR8580_18UZUyWRjynd&index=2',
                                             help='URL of a video for showcasing by instance.')
    shopify_instance_video_embed_code = fields.Html(compute="_compute_shopify_instance_video_embed_code",
                                                    sanitize=False)

    shopify_api_video_url = fields.Char('API Video URL',
                                        default='https://www.youtube.com/watch?v=8QgZ4bp-7MA&list=PLZGehiXauylZAowR8580_18UZUyWRjynd&index=1&t=4s',
                                        help='URL of a video for showcasing by instance.')
    shopify_api_video_embed_code = fields.Html(compute="_compute_shopify_instance_video_embed_code",
                                               sanitize=False)

    @api.depends('shopify_instance_video_url', 'shopify_api_video_url')
    def _compute_shopify_instance_video_embed_code(self):
        for image in self:
            image.shopify_instance_video_embed_code = get_video_embed_code(image.shopify_instance_video_url)
            image.shopify_api_video_embed_code = get_video_embed_code(image.shopify_api_video_url)

    def create_pricelist(self, shop_currency):
        """
        This method creates pricelist from currency of the Shopify store.
        @author: Maulik Barad on Date 25-Sep-2020.
        @param shop_currency: Currency got from shopify store.
        """
        currency_obj = self.env["res.currency"]
        pricelist_obj = self.env["product.pricelist"]

        currency_id = currency_obj.search([("name", "=", shop_currency)], limit=1)

        if not currency_id:
            currency_id = currency_obj.search([("name", "=", shop_currency), ("active", "=", False)], limit=1)
            currency_id.write({"active": True})
        if not currency_id:
            currency_id = self.env.user.currency_id

        price_list_name = self.name + " " + "PriceList"
        pricelist = pricelist_obj.search([("name", "=", price_list_name),
                                          ("currency_id", "=", currency_id.id),
                                          ("company_id", "=", self.company_id_sp.id)],
                                         limit=1)
        if not pricelist:
            pricelist = pricelist_obj.create({"name": price_list_name,
                                              "currency_id": currency_id.id,
                                              "company_id": self.company_id_sp.id})

        return pricelist.id

    def shopify_test_connection(self):
        """This method used to verify whether Odoo is capable of connecting with Shopify store or not.
            @return : Action of type reload.
            @author: Haresh Mori @Emipro Technologies Pvt. Ltd on date 04/10/2019.
        """
        instance_obj = self.env["instance.sp.gts"]
        shopify_location_obj = self.env["location.sp.gts"]
        payment_gateway_obj = self.env["payment.gateway.sp.gts"]
        financial_status_obj = self.env["sale.auto.workflow.configuration.sp.gts"]

        instance_id = instance_obj.with_context(active_test=False).search(
            ["|", ("api_key", "=", self.api_key),
             ("host_sp", "=", self.host_sp)], limit=1)
        if instance_id:
            raise UserError(_(
                "An instance already exists for the given details \nShopify API key : '%s' \nShopify Host : '%s'" % (
                    self.api_key, self.host_sp)))

        shop_url = instance_obj.prepare_shopify_shop_url(self.host_sp, self.api_key, self.sp_password)

        shopify.ShopifyResource.set_site(shop_url)

        try:
            shop_id = shopify.Shop.current()
        except Exception as error:
            raise UserError(error)

        shop_detail = shop_id.to_dict()

        vals = self.prepare_val_for_instance_creation(shop_detail)

        shopify_instance = instance_obj.create(vals)
        shopify_location_obj.import_shopify_locations(shopify_instance)

        payment_gateway_obj.import_payment_gateway(shopify_instance)
        financial_status_obj.create_financial_status(shopify_instance, "paid")

        if self._context.get('is_calling_from_onboarding_panel', False):
            company = shopify_instance.company_id_sp
            shopify_instance.write({'is_instance_from_wiz': True})
            company.set_onboarding_step_done('shopify_instance_onboarding_state')
            company.write({'is_create_shopify_more_instance': True})

        return {
            "type": "ir.actions.client",
            "tag": "reload",
        }

    def prepare_val_for_instance_creation(self, shop_detail):
        """ This method is used to prepare a vals for instance creation.
            :param shop_detail: Response of shopify.
            @return: vals
            @author: Haresh Mori @Emipro Technologies Pvt. Ltd on date 26 October 2020 .
            Task_id: 167537 - Code refactoring
        """
        warehouse_obj = self.env['stock.warehouse']
        ir_model_obj = self.env["ir.model.fields"]
        shop_currency = shop_detail.get("currency")
        warehouse = warehouse_obj.search([('company_id', '=', self.company_id_sp.id)], limit=1, order='id')
        pricelist_id = self.create_pricelist(shop_currency)

        stock_field = ir_model_obj.search(
            [("model_id.model", "=", "product.product"), ("name", "=", "free_qty")],
            limit=1)
        vals = {
            "name": self.name,
            "api_key": self.api_key,
            "sp_password": self.sp_password,
            "shared_secret": self.shared_secret,
            "host_sp": self.host_sp,
            "company_id_sp": self.company_id_sp.id,
            "shopify_warehouse_id": warehouse.id,
            "time_zone_store": shop_detail.get("iana_timezone"),
            "sp_pricelist_id": pricelist_id or False,
            "apply_tax_in_order": "create_shopify_tax",
            "stock_field": stock_field and stock_field.id or False
        }
        return vals

    @api.model
    def action_shopify_open_shopify_instance_wizard(self):
        """ Called by onboarding panel above the Instance."""
        action = self.env["ir.actions.actions"]._for_xml_id(
            "shopify_ept.shopify_on_board_instance_configuration_action")
        action['context'] = {'is_calling_from_onboarding_panel': True}
        instance = self.env['instance.sp.gts'].search_shopify_instance()
        if instance:
            action.get('context').update({
                'default_name': instance.name,
                'default_shopify_host': instance.host_sp,
                'default_api_key': instance.api_key,
                'default_sp_password': instance.sp_password,
                'default_shopify_shared_secret': instance.shared_secret,
                'default_shopify_company_id': instance.company_id_sp.id,
                'is_already_instance_created': True,
            })
            company = instance.company_id_sp
            if company.shopify_instance_onboarding_state != 'done':
                company.set_onboarding_step_done('shopify_instance_onboarding_state')
        return action

    def reset_credentials(self):
        """
        This method set the new credentials and check if connection can be made properly.
        @author: Maulik Barad on Date 01-Oct-2020.
        """
        shopify_instance_obj = self.env["instance.sp.gts"]
        context = self.env.context
        instance_id = context.get("instance_id")

        instance = shopify_instance_obj.browse(instance_id)
        if instance.api_key == self.api_key or instance.sp_password == self.sp_password or \
                instance.shared_secret == self.shared_secret:
            raise UserError(_("Entered credentials are same as previous.\nPlease verify the credentials once."))

        vals = {"api_key": self.api_key,
                "sp_password": self.sp_password,
                "shared_secret": self.shared_secret}
        instance.shopify_test_connection(vals)
        if context.get("test_connection"):
            return {"type": "ir.actions.client", "tag": "display_notification",
                    "params": {"title": "Shopify",
                               "message": "New Credentials are working properly!",
                               "sticky": False}}
        instance.write(vals)

        return True


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    def _get_shopify_default_financial_statuses(self):
        if self._context.get('default_shopify_instance_id', False):
            financial_status_ids = self.env['sale.auto.workflow.configuration.sp.gts'].search(
                [('instance_id', '=', self._context.get('default_shopify_instance_id', False))]).ids
            return [(6, 0, financial_status_ids)]

    instance_id = fields.Many2one("instance.sp.gts", "Shopify Instance")
    company_id_sp = fields.Many2one("res.company", string="Shopify Instance Company",
                                         help="Orders and Invoices will be generated of this company.")
    shopify_warehouse_id = fields.Many2one("stock.warehouse", string="Shopify Warehouse",
                                           domain="[('company_id', '=',company_id_sp)]")
    sp_sp_auto_import_product = fields.Boolean(string="Auto Create Product if not found?")
    sync_product_by = fields.Selection([("sku", "Internal Reference(SKU)"), ("barcode", "Barcode"),
                                                  ("sku_or_barcode", "Internal Reference(SKU) and Barcode")],
                                                 string="Sync Product With", default="sku")
    sp_pricelist_id = fields.Many2one("product.pricelist", string="Shopify Pricelist")
    stock_field = fields.Many2one("ir.model.fields", string="Stock Field")
    sp_section_id = fields.Many2one("crm.team", "Shopify Sales Team")
    shopify_is_use_default_sequence = fields.Boolean("Use Odoo Default Sequence in Shopify Orders",
                                                     help="If checked,Then use default sequence of odoo while create "
                                                          "sale order.")
    order_prefix_sp = fields.Char(size=10, string="Order Prefix", help="Enter your order prefix")
    shopify_apply_tax_in_order = fields.Selection(
        [("odoo_tax", "Odoo Default Tax Behaviour"), ("create_shopify_tax", "Create New Tax If Not Found")],
        copy=False, default="create_shopify_tax", help=""" For Shopify Orders :- \n
                    1) Odoo Default Tax Behaviour - The Taxes will be set based on Odoo's default functional 
                    behaviour i.e. based on Odoo's Tax and Fiscal Position configurations. \n
                    2) Create New Tax If Not Found - System will search the tax data received 
                    from Shopify in Odoo, will create a new one if it fails in finding it.""")
    shopify_invoice_tax_account_id = fields.Many2one("account.account", string="Invoice Tax Account For Shopify Tax")
    shopify_credit_tax_account_id = fields.Many2one("account.account", string="Credit Note Tax Account For Shopify Tax")
    shopify_notify_customer = fields.Boolean("Notify Customer about Update Order Status?",
                                             help="If checked,Notify the customer via email about Update Order Status")
    user_sp_ids = fields.Many2many("res.users", "shopify_res_config_settings_res_users_rel",
                                        "res_config_settings_id", "res_users_id", string="Responsible User")
    activity_type_id = fields.Many2one("mail.activity.type", string="Shopify Activity Type")
    deadline_date_sp = fields.Integer("Deadline Lead Days for Shopify", default=1,
                                           help="its add number of  days in schedule activity deadline date ")
    is_sp_create_schedule = fields.Boolean("Create Schedule activity ? ", default=False,
                                                help="If checked, Then Schedule Activity create on order dara queues"
                                                     " will any queue line failed.")
    shopify_sync_product_with_images = fields.Boolean("Shopify Sync/Import Images?", default=False,
                                                      help="Check if you want to import images along with products")
    cr_sp_products_webhook = fields.Boolean("Manage Shopify Products via Webhooks",
                                                     help="True : It will create all product related webhooks.\n"
                                                          "False : All product related webhooks will be deactivated.")
    create_shopify_customers_webhook = fields.Boolean("Manage Shopify Customers via Webhooks",
                                                      help="True : It will create all customer related webhooks.\n"
                                                           "False : All customer related webhooks will be deactivated.")
    orders_webhook = fields.Boolean("Manage Shopify Orders via Webhooks",
                                                   help="True : It will create all order related webhooks.\n"
                                                        "False : All order related webhooks will be deactivated.")
    pos_customer_id = fields.Many2one("res.partner", "Default POS customer",
                                                      help="This customer will be set in POS order, when"
                                                           "customer is not found.",
                                                      domain="[('customer_rank','>', 0)]")
    date_order_import_last = fields.Datetime(string="Import Unshipped Orders ",
                                             help="Last date of sync orders from Shopify to Odoo")
    shipped_order_import_date_last = fields.Datetime(string="Import Shipped Orders",
                                                     help="Last date of sync shipped orders from Shopify to Odoo")
    cancel_order_import_date_last = fields.Datetime(string="Import Cancel Orders",
                                                    help="Last date of sync shipped orders from Shopify to Odoo")
    shopify_last_date_customer_import = fields.Datetime(string="Import Customers",
                                                        help="it is used to store last import customer date")
    last_date_of_update_stock = fields.Datetime(string="Update Stock",
                                                     help="it is used to store last update inventory stock date")
    last_date_product_import = fields.Datetime(string="Import Products",
                                                       help="it is used to store last import product date")
    settlement_report_journal_id = fields.Many2one("account.journal", string="Payout Report Journal")
    shopify_payout_last_date_import = fields.Date(string="Import Payout Reports",
                                                  help="It is used to store last update shopify payout report")
    shopify_financial_status_ids = fields.Many2many('sale.auto.workflow.configuration.sp.gts',
                                                    'shopify_sale_auto_workflow_conf_rel',
                                                    'financial_onboarding_status_id', 'workflow_id',
                                                    string='Shopify Financial Status',
                                                    default=_get_shopify_default_financial_statuses)
    shopify_set_sales_description_in_product = fields.Boolean("Use Sales Description of Odoo Product for shopify",
                                                              config_parameter="shopify_ept.set_sales_description",
                                                              help="In both odoo products and Woocommerce layer products, "
                                                                   "it is used to set the description. For more details, "
                                                                   "please read the following summary.")
    sp_order_status_ids = fields.Many2many('import.shopify.order.status',
                                                'shopify_config_settings_order_status_rel',
                                                'shopify_config_id', 'status_id',
                                                "Shopify Import Order Status",
                                                help="Select order status in which you want to import the orders from Shopify to Odoo.")
    gift_card_order_auto_fulfill = fields.Boolean(
        "Automatically fulfill only the gift cards of the order", default=True,
        help="If unchecked, It will fulfill qty from Odoo to shopify in update order status process")

    shopify_import_order_after_date = fields.Datetime(
        help="Connector only imports those orders which have created after a given date.")

    # Analytic
    sp_analytic_account_id = fields.Many2one('account.analytic.account', string='Shopify Analytic Account',
                                                  domain="['|', ('company_id', '=', False), ('company_id', '=', company_id_sp)]")
    analytic_tag_sp_ids = fields.Many2many('account.analytic.tag', 'shopify_res_config_analytic_account_tag_rel',
                                                string='Shopify Analytic Tags',
                                                domain="['|', ('company_id', '=', False), ('company_id', '=', company_id_sp)]")
    shopify_lang_id = fields.Many2one('res.lang', string='Shopify Instance Language',
                                      help="Select language for Shopify customer.")
    # presentment currency
    order_currency_vbl = fields.Boolean(string="Import order in customer visible currency?")

    is_delivery_fee = fields.Boolean(string='Are you selling for Colorado State(US)')
    delivery_name_fee = fields.Char(string='Delivery fee name')

    show_net_profit_report = fields.Boolean(string='Shopify Net Profit Report',
                                            config_parameter="shopify_ept.show_net_profit_report")
    is_shopify_dgt = fields.Boolean(string="Send Periodic Digest?")
    is_multi_warehouse_delivery = fields.Boolean(string="Is Delivery from Multiple warehouse?")

    @api.onchange("instance_id")
    def onchange_shopify_instance_id(self):
        instance = self.instance_id or False
        if instance:
            self.company_id_sp = instance.company_id_sp and instance.company_id_sp.id or False
            self.shopify_warehouse_id = instance.shopify_warehouse_id and instance.shopify_warehouse_id.id or False
            self.sp_sp_auto_import_product = instance.sp_sp_auto_import_product or False
            self.sync_product_by = instance.sync_product_by
            self.sp_pricelist_id = instance.sp_pricelist_id and instance.sp_pricelist_id.id or False
            self.stock_field = instance.stock_field and instance.stock_field.id or False
            self.sp_section_id = instance.sp_section_id.id or False
            self.order_prefix_sp = instance.order_prefix_sp
            self.shopify_is_use_default_sequence = instance.is_default_sequence
            self.shopify_apply_tax_in_order = instance.apply_tax_in_order
            self.shopify_invoice_tax_account_id = instance.invoice_tax_account_id and \
                                                  instance.invoice_tax_account_id.id or False
            self.shopify_credit_tax_account_id = instance.credit_tax_account_id and \
                                                 instance.credit_tax_account_id.id or False
            self.shopify_notify_customer = instance.notify_customer
            self.user_sp_ids = instance.user_sp_ids or False
            self.activity_type_id = instance.activity_type_id or False
            self.deadline_date_sp = instance.deadline_date_sp or False
            self.is_sp_create_schedule = instance.is_sp_create_schedule or False
            self.shopify_sync_product_with_images = instance.sync_images_of_product or False
            self.cr_sp_products_webhook = instance.cr_sp_products_webhook
            self.create_shopify_customers_webhook = instance.create_shopify_customers_webhook
            self.orders_webhook = instance.orders_webhook

            self.pos_customer_id = instance.pos_customer_id
            self.date_order_import_last = instance.date_order_import_last or False
            self.shipped_order_import_date_last = instance.shipped_order_import_date_last or False
            self.cancel_order_import_date_last = instance.cancel_order_import_date_last or False
            self.shopify_last_date_customer_import = instance.shopify_last_date_customer_import or False
            self.last_date_of_update_stock = instance.last_date_of_update_stock or False
            self.last_date_product_import = instance.last_date_product_import or False
            self.shopify_payout_last_date_import = instance.payout_last_import_date or False
            self.settlement_report_journal_id = instance.settlement_report_journal_id or False
            self.sp_order_status_ids = instance.sp_order_status_ids.ids
            self.gift_card_order_auto_fulfill = instance.gift_card_order_auto_fulfill
            self.shopify_import_order_after_date = instance.after_date_import_order or False
            self.sp_analytic_account_id = instance.sp_analytic_account_id.id or False
            self.analytic_tag_sp_ids = instance.analytic_tag_sp_ids.ids
            self.shopify_lang_id = instance.shopify_lang_id and instance.shopify_lang_id.id or False
            self.order_currency_vbl = instance.order_currency_vbl or False
            self.is_shopify_dgt = instance.is_shopify_dgt or False
            self.is_delivery_fee = instance.is_delivery_fee or False
            self.delivery_name_fee = instance.delivery_name_fee
            self.is_multi_warehouse_delivery = instance.is_multi_warehouse_delivery or False

    def execute(self):
        """This method used to set value in an instance of configuration.
            @param : self
            @author: Haresh Mori @Emipro Technologies Pvt. Ltd on date 04/10/2019.
        """
        instance = self.instance_id
        values = {}
        res = super(ResConfigSettings, self).execute()
        IrModule = self.env['ir.module.module']
        exist_module = IrModule.search([('name', '=', 'shopify_net_profit_report_ept'), ('state', '=', 'installed')])
        if instance:
            values["shopify_warehouse_id"] = self.shopify_warehouse_id and self.shopify_warehouse_id.id or False
            values["sp_sp_auto_import_product"] = self.sp_sp_auto_import_product or False
            values["sync_product_by"] = self.sync_product_by
            values["sp_pricelist_id"] = self.sp_pricelist_id and self.sp_pricelist_id.id or False
            values["stock_field"] = self.stock_field and self.stock_field.id or False
            values["sp_section_id"] = self.sp_section_id and self.sp_section_id.id or False
            values["order_prefix_sp"] = self.order_prefix_sp
            values["is_default_sequence"] = self.shopify_is_use_default_sequence
            values["apply_tax_in_order"] = self.shopify_apply_tax_in_order
            values["invoice_tax_account_id"] = self.shopify_invoice_tax_account_id and \
                                               self.shopify_invoice_tax_account_id.id or False
            values["credit_tax_account_id"] = self.shopify_credit_tax_account_id and \
                                              self.shopify_credit_tax_account_id.id or False
            values["notify_customer"] = self.shopify_notify_customer
            values["activity_type_id"] = self.activity_type_id and self.activity_type_id.id \
                                                 or False
            values["deadline_date_sp"] = self.deadline_date_sp or False
            values.update({"user_sp_ids": [(6, 0, self.user_sp_ids.ids)]})
            values["is_sp_create_schedule"] = self.is_sp_create_schedule
            values["sync_images_of_product"] = self.shopify_sync_product_with_images or False
            values["cr_sp_products_webhook"] = self.cr_sp_products_webhook
            values["create_shopify_customers_webhook"] = self.create_shopify_customers_webhook
            values["orders_webhook"] = self.orders_webhook
            values["pos_customer_id"] = self.pos_customer_id.id
            values["date_order_import_last"] = self.date_order_import_last
            values["shipped_order_import_date_last"] = self.shipped_order_import_date_last
            values["cancel_order_import_date_last"] = self.cancel_order_import_date_last
            values["shopify_last_date_customer_import"] = self.shopify_last_date_customer_import
            values["last_date_of_update_stock"] = self.last_date_of_update_stock
            values["last_date_product_import"] = self.last_date_product_import
            values["payout_last_import_date"] = self.shopify_payout_last_date_import or False
            values["settlement_report_journal_id"] = self.settlement_report_journal_id or False
            values['sp_order_status_ids'] = [(6, 0, self.sp_order_status_ids.ids)]
            values["gift_card_order_auto_fulfill"] = self.gift_card_order_auto_fulfill
            values["after_date_import_order"] = self.shopify_import_order_after_date
            values["sp_analytic_account_id"] = self.sp_analytic_account_id and \
                                                    self.sp_analytic_account_id.id or False
            values["analytic_tag_sp_ids"] = [(6, 0, self.analytic_tag_sp_ids.ids)]
            values['shopify_lang_id'] = self.shopify_lang_id and self.shopify_lang_id.id or False
            values['order_currency_vbl'] = self.order_currency_vbl or False
            values['is_shopify_dgt'] = self.is_shopify_dgt or False
            values["is_delivery_fee"] = self.is_delivery_fee
            values["delivery_name_fee"] = self.delivery_name_fee
            values["is_multi_warehouse_delivery"] = self.is_multi_warehouse_delivery or False

            product_webhook_changed = customer_webhook_changed = order_webhook_changed = False
            if instance.cr_sp_products_webhook != self.cr_sp_products_webhook:
                product_webhook_changed = True
            if instance.create_shopify_customers_webhook != self.create_shopify_customers_webhook:
                customer_webhook_changed = True
            if instance.orders_webhook != self.orders_webhook:
                order_webhook_changed = True
            instance.write(values)

            if product_webhook_changed:
                instance.configure_shopify_product_webhook()
            if customer_webhook_changed:
                instance.configure_shopify_customer_webhook()
            if order_webhook_changed:
                instance.configure_shopify_order_webhook()

        if not self.show_net_profit_report and exist_module:
            exist_module.with_user(SUPERUSER_ID).button_immediate_uninstall()

        return res

    def download_shopify_net_profit_report_module(self):
        """
        This Method relocates download zip file of Shopify Net Profit Report module.
        @return: This Method return file download file.
        @author: Meera Sidapara @Emipro Technologies Pvt. Ltd on date 08 August 2022.
        """
        attachment = self.env['ir.attachment'].search(
            [('name', '=', 'shopify_net_profit_report_ept.zip')])
        return {
            'type': 'ir.actions.act_url',
            'url': '/web/content/%s?download=true' % attachment.id,
            'target': 'new',
            'nodestroy': False,
        }

    @api.onchange("is_shopify_dgt")
    def onchange_is_shopify_digest(self):
        """
        This method is used to create digest record based on Shopify instance.
        @author: Meera Sidapara on date 13-July-2022.
        @task: 194458 - Digest email development
        """
        try:
            digest_exist = self.env.ref('shopify_ept.digest_shopify_instance_%d' % self.instance_id.id)
        except:
            digest_exist = False
        if self.is_shopify_dgt:
            shopify_cron = self.env['cron.configuration.sp.gts']
            vals = self.prepare_val_for_digest()
            if digest_exist:
                vals.update({'name': digest_exist.name})
                digest_exist.write(vals)
            else:
                core_record = shopify_cron.check_core_shopify_cron(
                    "common_connector_library.connector_digest_digest_default")

                new_instance_digest = core_record.copy(default=vals)
                name = 'digest_shopify_instance_%d' % (self.instance_id.id)
                self.create_digest_data(name, new_instance_digest)
        else:
            if digest_exist:
                digest_exist.write({'state': 'deactivated'})

    def prepare_val_for_digest(self):
        """ This method is used to prepare a vals for the digest configuration.
            @author: Meera Sidapara @Emipro Technologies Pvt. Ltd on date 13 July 2022.
            Task_id: 194458 - Digest email development
        """
        vals = {'state': 'activated',
                'name': 'Shopify : ' + self.instance_id.name + ' Periodic Digest',
                'module_name': 'shopify_ept',
                'instance_id': self.instance_id.id,
                'company_id': self.instance_id.company_id_sp.id}
        return vals

    def create_digest_data(self, name, new_instance_digest):
        """ This method is used to create a digest record of ir model data
            @author: Meera Sidapara @Emipro Technologies Pvt. Ltd on date 13 July 2022.
            Task_id: 194458 - Digest email development
        """
        self.env['ir.model.data'].create({'module': 'shopify_ept',
                                          'name': name,
                                          'model': 'digest.digest',
                                          'res_id': new_instance_digest.id,
                                          'noupdate': True})

    @api.model
    def action_shopify_open_basic_configuration_wizard(self):
        """
           Usage: return the action for open the basic configurations wizard
           @Task:   166992 - Shopify Onboarding panel
           @author: Dipak Gogiya
           :return: True
        """
        try:
            view_id = self.env.ref('shopify_ept.shopify_basic_configurations_onboarding_wizard_view')
        except:
            return True
        return self.shopify_res_config_view_action(view_id)

    @api.model
    def action_shopify_open_financial_status_configuration_wizard(self):
        """
           Usage: return the action for open the basic configurations wizard
           @Task:   166992 - Shopify Onboarding panel
           @author: Dipak Gogiya
           :return: True
        """
        try:
            view_id = self.env.ref('shopify_ept.shopify_financial_status_onboarding_wizard_view')
        except:
            return True
        return self.shopify_res_config_view_action(view_id)

    def shopify_res_config_view_action(self, view_id):
        """
           Usage: return the action for open the configurations wizard
           @Task:   166992 - Shopify Onboarding panel
           @author: Dipak Gogiya
           :return: True
        """
        action = self.env["ir.actions.actions"]._for_xml_id(
            "shopify_ept.action_shopify_instance_config")
        action_data = {'view_id': view_id.id, 'views': [(view_id.id, 'form')], 'target': 'new',
                       'name': 'Configurations'}
        instance = self.env['instance.sp.gts'].search_shopify_instance()
        if instance:
            action['context'] = {'default_shopify_instance_id': instance.id}
        else:
            action['context'] = {}
        action.update(action_data)
        return action

    def shopify_save_basic_configurations(self):
        """
           Usage: Save the basic configuration changes in the instance
           @Task:   166992 - Shopify Onboarding panel
           @author: Dipak Gogiya
           :return: True
        """
        instance = self.instance_id
        if instance:
            basic_configuration_dict = {
                'company_id_sp': self.company_id_sp and self.company_id_sp.id or False,
                'shopify_warehouse_id': self.shopify_warehouse_id and self.shopify_warehouse_id.id or False,
                'sp_sp_auto_import_product': self.sp_sp_auto_import_product or False,
                'sync_images_of_product': self.shopify_sync_product_with_images or False,
                'sync_product_by': self.sync_product_by or False,
                'sp_pricelist_id': self.sp_pricelist_id and self.sp_pricelist_id.id or False,
                'sp_section_id': self.sp_section_id and self.sp_section_id.id or False,
                'is_default_sequence': self.shopify_is_use_default_sequence,
                'order_prefix_sp': self.order_prefix_sp or False,
                'pos_customer_id': self.pos_customer_id.id,
                'apply_tax_in_order': self.shopify_apply_tax_in_order,
                'invoice_tax_account_id': self.shopify_invoice_tax_account_id and
                                          self.shopify_invoice_tax_account_id.id or False,
                'credit_tax_account_id': self.shopify_credit_tax_account_id and
                                         self.shopify_credit_tax_account_id.id or False,
                'after_date_import_order': self.shopify_import_order_after_date,
                'sp_analytic_account_id': self.sp_analytic_account_id.id or False,
                'analytic_tag_sp_ids': self.analytic_tag_sp_ids.ids or False,
                'shopify_lang_id': self.shopify_lang_id and self.shopify_lang_id.id or False,
            }

            instance.write(basic_configuration_dict)
            company = instance.company_id_sp
            company.set_onboarding_step_done('shopify_basic_configuration_onboarding_state')
        return True

    def shopify_save_financial_status_configurations(self):
        """
            Usage: Save the changes in the Instance.
            @Task:   166992 - Shopify Onboarding panel
            @author: Dipak Gogiya, 22/09/2020
            :return: True
        """
        instance = self.instance_id
        if instance:
            product_webhook_changed = customer_webhook_changed = order_webhook_changed = False
            if instance.cr_sp_products_webhook != self.cr_sp_products_webhook:
                product_webhook_changed = True
            if instance.create_shopify_customers_webhook != self.create_shopify_customers_webhook:
                customer_webhook_changed = True
            if instance.orders_webhook != self.orders_webhook:
                order_webhook_changed = True

            instance.write({
                'stock_field': self.stock_field,
                'date_order_import_last': self.date_order_import_last,
                'shipped_order_import_date_last': self.shipped_order_import_date_last,
                'notify_customer': self.shopify_notify_customer,
                'settlement_report_journal_id': self.settlement_report_journal_id or False,
                'cr_sp_products_webhook': self.cr_sp_products_webhook,
                'create_shopify_customers_webhook': self.create_shopify_customers_webhook,
                'orders_webhook': self.orders_webhook,
            })

            if product_webhook_changed:
                instance.configure_shopify_product_webhook()
            if customer_webhook_changed:
                instance.configure_shopify_customer_webhook()
            if order_webhook_changed:
                instance.configure_shopify_order_webhook()

            company = instance.company_id_sp
            company.set_onboarding_step_done('shopify_financial_status_onboarding_state')
            financials_status = self.env['sale.auto.workflow.configuration.sp.gts'].search(
                [('instance_id', '=', instance.id)])
            unlink_for_financials_status = financials_status - self.shopify_financial_status_ids
            unlink_for_financials_status.unlink()
        return True
