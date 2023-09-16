from odoo import models, _


class ShopifyOnboardingConfirmationEpt(models.TransientModel):
    _name = 'onboarding.confirmation.sp.gts'
    _description = 'Shopify Onboarding Confirmation'

    def yes(self):
        instance_id = self._context.get('instance_id', False)
        if instance_id:
            instance = self.env['instance.sp.gts'].browse(instance_id)
            company = instance.company_id_sp
            company.write({
                'shopify_instance_onboarding_state': 'not_done',
                'shopify_basic_configuration_onboarding_state': 'not_done',
                'shopify_financial_status_onboarding_state': 'not_done',
                'shopify_cron_configuration_onboarding_state': 'not_done',
                'is_create_shopify_more_instance': False
            })
            instance.write({'is_configurations_done_wz': True})
            return {
                'effect': {
                    'fadeout': 'slow',
                    'message': _(
                        "Congratulations, You have done All Configurations of the instance: %s", str(instance.name)),
                    'img_url': '/web/static/src/img/smile.svg',
                    'type': 'rainbow_man',
                }
            }
        return {
            'type': 'ir.actions.client',
            'tag': 'reload',
        }

    def no(self):
        """
           Usage: Unsave the changes and reload the page.
           @Task:   166992 - Shopify Onboarding panel
           @author: Dipak Gogiya
           :return: action of reload the page
        """
        return {
            'type': 'ir.actions.client',
            'tag': 'reload',
        }
