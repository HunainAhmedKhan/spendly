odoo.define('Hii_POS_Report.OrderReceipt', function(require) {
    'use strict';

    const PosComponent = require('point_of_sale.PosComponent');
    const Registries = require('point_of_sale.Registries');
    const Orders = require('point_of_sale.OrderReceipt');

    const { onWillUpdateProps } = owl;

    class OrderReceipt extends Orders {
        setup() {
            super.setup();
            this._receiptEnv = this.props.order.getOrderReceiptEnv();

            onWillUpdateProps((nextProps) => {
                this._receiptEnv = nextProps.order.getOrderReceiptEnv();
            });
        }
        get receipt() {
        debugger;
            this._receiptEnv.receipt.number = posmodel.config.phone_number;
            this._receiptEnv.receipt.pos_name = posmodel.config.name;
            
            this._receiptEnv.receipt.pos_add_eng = posmodel.config.add_english;
            this._receiptEnv.receipt.pos_add_arb = posmodel.config.add_arabic;
            
            var total = 0;
            var discount = 0;

           
           
            debugger;
            for (var i=0 ; i< this._receiptEnv.orderlines.length; i++){
                this._receiptEnv.orderlines[i].product.display_name = this.receiptEnv.receipt.orderlines[i].product_name_wrapped[0]
              
            }


            for (var i=0 ; i< this._receiptEnv.orderlines.length; i++){
                this._receiptEnv.orderlines[i].price = parseFloat(this._receiptEnv.orderlines[i].price).toFixed(3);
                var product_amount = parseFloat(this._receiptEnv.orderlines[i].price).toFixed(3) * parseFloat(this._receiptEnv.orderlines[i].quantity).toFixed(3);
                   this._receiptEnv.orderlines[i].total_amount_product = parseFloat(product_amount).toFixed(3);

            }

            this.receiptEnv.receipt.total_without_tax = parseFloat(this.receiptEnv.receipt.total_without_tax).toFixed(3)

            return this.receiptEnv.receipt;
        }


        


    }
    OrderReceipt.template = 'OrderReceipt';

    Registries.Component.add(OrderReceipt);

    return OrderReceipt;
});



