odoo.define('bi_pos_limit_customer.PartnerDetailsEdit', function (require) {
'use strict';

    const PosComponent = require('point_of_sale.PosComponent');
    const PartnerDetailsEdit = require('point_of_sale.PartnerDetailsEdit');
    const Registries = require('point_of_sale.Registries');
    const { useListener } = require("@web/core/utils/hooks");

    const LimitCustomer = (PartnerDetailsEdit) =>
        class extends PartnerDetailsEdit {
            setup() {
                super.setup();
            }
            saveChanges() {
                let processedChanges = {};
                for (let [key, value] of Object.entries(this.changes)) {
                    if (this.intFields.includes(key)) {
                        processedChanges[key] = parseInt(value) || false;
                    } else {
                        processedChanges[key] = value;
                    }
                }
                if ((!this.props.partner.name && !processedChanges.name) ||
                    processedChanges.name === '' ){
                    return this.showPopup('ErrorPopup', {
                      title: _t('A Customer Name Is Required'),
                    });
                }
                processedChanges.id = this.props.partner.id || false;
                processedChanges.available_pos = true;
                console.log("props", processedChanges)
                this.trigger('save-changes', { processedChanges });
            }
        }
    Registries.Component.extend(PartnerDetailsEdit, LimitCustomer);

    return PartnerDetailsEdit;
});