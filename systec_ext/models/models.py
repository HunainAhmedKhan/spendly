
from odoo import models, fields,api
from odoo.exceptions import UserError

class ConsignmentHandling(models.Model):
    _name = "consignment.handling"
    _description = "Consignment Handling"
    _order = "date desc, id desc"

    name = fields.Char(
        string="Reference",copy=False
    )

    customer_id = fields.Many2one(
        "res.partner",
        string="Customer",
    )

    bill_number = fields.Char(
        string="BL Number",
    )

    container_number = fields.Char(
        string="Container Number",
    )

    price = fields.Float(
        string="Price",
    )

    note = fields.Text(
        string="Notes",
    )


    date = fields.Datetime(string="Entry Date", default=fields.Datetime.now )


    receipt_count = fields.Integer(
        compute="_compute_picking_count",
        string="Receipts",
    )

    delivery_count = fields.Integer(
        compute="_compute_picking_count",
        string="Deliveries",
    )

    invoice_count = fields.Integer(
        string="Invoices",
        compute="_compute_account_move_count",
    )

    bill_count = fields.Integer(
        string="Bills",
        compute="_compute_account_move_count",
    )

    total_cbm = fields.Float(
        string="Received CBM",
        compute="_compute_cbm",
        store=True,
        digits=(16, 3),
    )

    out_cbm = fields.Float(
        string="Delivered CBM",
        compute="_compute_cbm",
        store=True,
        digits=(16, 3),
    )

    left_cbm = fields.Float(
        string="Left CBM",
        compute="_compute_cbm",
        store=True,
        digits=(16, 3),
    )

    @api.depends("bill_number")
    def _compute_cbm(self):
        StockPicking = self.env["stock.picking"]

        for rec in self:
            # Incoming Receipts
            receipts = StockPicking.search([
                ("bill_number", "=", rec.bill_number),
                ("state", "=", "done"),
                ("picking_type_code", "=", "incoming"),
            ])

            # Outgoing Deliveries
            deliveries = StockPicking.search([
                ("bill_number", "=", rec.bill_number),
                ("state", "=", "done"),
                ("picking_type_code", "=", "outgoing"),
            ])

            received_cbm = sum(receipts.mapped("move_ids.total_cbm"))
            delivered_cbm = sum(deliveries.mapped("move_ids.total_cbm"))

            rec.total_cbm = received_cbm
            rec.out_cbm = delivered_cbm
            rec.left_cbm = received_cbm - delivered_cbm


    def _compute_account_move_count(self):
        for rec in self:
            rec.invoice_count = self.env["account.move"].search_count([
                ("bill_number", "=", rec.bill_number),
                ("move_type", "=", "out_invoice")
            ])

            rec.bill_count = self.env["account.move"].search_count([
                ("bill_number", "=", rec.bill_number),
                ("move_type", "=", "in_invoice")
            ])

    def action_view_invoices(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Customer Invoices",
            "res_model": "account.move",
            "view_mode": "list,form",
            "domain": [
                ("bill_number", "=",  self.bill_number),("partner_id", "=", self.customer_id.id),
                ("move_type", "=", "out_invoice"),
            ],
            "context": {
                "default_move_type": "out_invoice", 'default_invoice_origin': self.name,'default_partner_id': self.customer_id.id,'default_bill_number': self.bill_number},
        }

    def action_view_bills(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Vendor Bills",
            "res_model": "account.move",
            "view_mode": "list,form",
            "domain": [
                ("bill_number", "=", self.name),
                ("move_type", "=", "in_invoice"),
            ],
            "context": {
                "default_move_type": "in_invoice",
                'default_invoice_origin': self.name,'default_ref': self.bill_number,'default_bill_number': self.bill_number},
        }

    @api.model_create_multi
    def create(self, vals):

        for val in vals:
            seq = self.env["ir.sequence"].next_by_code("consignment.handling") or "New"
            print(val)
            val.update({"name": seq or ""})
            print(val)
        return super(ConsignmentHandling, self).create(vals)


    def _compute_picking_count(self):
        for rec in self:
            rec.receipt_count = self.env["stock.picking"].search_count([("partner_id", "=", self.customer_id.id),("origin", "=",self.name),("picking_type_id.code", "=", "incoming")])
            rec.delivery_count = self.env["stock.picking"].search_count([("partner_id", "=", self.customer_id.id),("origin", "=",self.name),("picking_type_id.code", "=", "outgoing")])

    def action_view_receipts(self):
        self.ensure_one()
        picking_type = self.env["stock.picking.type"].search(
            [("code", "=", "incoming")], limit=1
        )

        return {
            "type": "ir.actions.act_window",
            "name": "Receipts",
            "res_model": "stock.picking",
            "view_mode": "list,form",
            "domain": [("partner_id", "=", self.customer_id.id),("origin", "=", self.name),("picking_type_id.code", "=", "incoming")],
            'context': {'default_partner_id': self.customer_id.id, 'default_origin': self.name,'default_picking_type_id':picking_type.id}
        }

    def action_view_deliveries(self):
        self.ensure_one()
        picking_type = self.env["stock.picking.type"].search(
            [("code", "=", "outgoing")], limit=1
        )

        return {
            "type": "ir.actions.act_window",
            "name": "Deliveries",
            "res_model": "stock.picking",
            "view_mode": "list,form",
            "domain": [("partner_id", "=", self.customer_id.id),("origin", "=", self.name),("picking_type_id.code", "=", "outgoing")],
            'context': {'default_partner_id': self.customer_id.id,'default_origin':self.name,'default_picking_type_id':picking_type.id}
        }

class AccountMove(models.Model):
    _inherit = "account.move"

    bill_number = fields.Char(
        string="BL Number"
    )

    def action_add_bills(self):
        bills = self.env["account.move"].search([
            ("move_type", "=", "in_invoice"),
            ("state", "=", "posted"),
            ("bill_number", "=", self.bill_number),
        ])
        line_vals = []
        for bill in bills:
            for line in bill.invoice_line_ids:
                line_vals.append((0, 0, {
                    "product_id": line.product_id.id,
                    "name": line.name,
                    "quantity": line.quantity,
                    "price_unit": line.price_unit,
                    "tax_ids": [(6, 0, line.tax_ids.ids)],
                    "product_uom_id": line.product_uom_id.id,
                }))
        if line_vals:
            self.write({
                "invoice_line_ids": line_vals,
            })
        return True

class ProductProduct(models.Model):
    _inherit = "product.product"

    cbm = fields.Float(
        string="CBM",
        digits=(16, 3),
    )

    @api.onchange("product_id")
    def _onchange_product_id_cbm(self):
        """Load CBM from product when product is selected."""
        if self.product_id:
            self.cbm = self.product_id.cbm

    @api.onchange("cbm")
    def _onchange_cbm(self):
        """Update product CBM whenever CBM is changed."""
        if self.product_id and self.cbm:
            self.product_id.cbm = self.cbm

    @api.model_create_multi
    def create(self, vals_list):
        moves = super().create(vals_list)
        for move in moves:
            if move.product_id and move.cbm:
                move.product_id.cbm = move.cbm
        return moves

    def write(self, vals):
        res = super().write(vals)
        if "cbm" in vals:
            for move in self:
                if move.product_id:
                    move.product_id.cbm = move.cbm
        return res

class StockMove(models.Model):
    _inherit = "stock.move"


    cbm = fields.Float(
        string="CBM",
        help="Total CBM for this stock move."
    )


    total_cbm = fields.Float(
        string="Total CBM",
        compute="_compute_total_cbm",
        store=True,
        digits=(16, 3),
    )

    @api.depends("product_uom_qty","quantity", "cbm")
    def _compute_total_cbm(self):
        for move in self:
            move.total_cbm = (move.cbm or 0.0) * move.quantity

class StockPicking(models.Model):
    _inherit = "stock.picking"

    bill_number = fields.Char(
        string="BL Number",
        required=True,
    )

    total_cbm = fields.Float(
        string="Total CBM",
        compute="_compute_total_cbm",
        store=True,
    )

    invoice_count = fields.Integer(
        string="Invoices",
        compute="_compute_account_move_count",
    )

    bill_count = fields.Integer(
        string="Bills",
        compute="_compute_account_move_count",
    )

    delivery_count = fields.Integer(
        compute="_compute_picking_count",
        string="Deliveries",
    )

    @api.depends("move_ids.total_cbm")
    def _compute_total_cbm(self):
        for picking in self:
            picking.total_cbm = sum(picking.move_ids.mapped("total_cbm"))

    def _compute_account_move_count(self):
        for rec in self:
            rec.invoice_count = self.env["account.move"].search_count([("bill_number", "=", rec.bill_number),("move_type", "=", "out_invoice")])
            rec.bill_count = self.env["account.move"].search_count([("bill_number", "=", rec.bill_number),("move_type", "=", "in_invoice")])

    def action_view_invoices(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Customer Invoices",
            "res_model": "account.move",
            "view_mode": "list,form",
            "domain": [("bill_number", "=",  self.bill_number),("move_type", "=", "out_invoice")],
            "context": {
                "default_move_type": "out_invoice",
                'default_invoice_origin':  self.bill_number,
                'default_bill_number': self.bill_number,
                'default_partner_id': self.partner_id.id,
                'default_ref': self.bill_number

            },
        }

    def _compute_picking_count(self):
        for rec in self:
            rec.delivery_count = self.env["stock.picking"].search_count([("partner_id", "=", self.partner_id.id),("origin", "=",self.origin),("picking_type_id.code", "=", "outgoing")])


    def action_view_bills(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Vendor Bills",
            "res_model": "account.move",
            "view_mode": "list,form",
            "domain": [
                ("bill_number", "=", self.bill_number),
                ("move_type", "=", "in_invoice"),
            ],
            "context": {
                "default_move_type": "in_invoice",
                'default_invoice_origin': self.bill_number,
                'default_bill_number': self.bill_number,
                'default_ref': self.bill_number
            },
        }

    def action_view_deliveries(self):
        self.ensure_one()
        picking_type = self.env["stock.picking.type"].search(
            [("code", "=", "outgoing")], limit=1
        )

        return {
            "type": "ir.actions.act_window",
            "name": "Deliveries",
            "res_model": "stock.picking",
            "view_mode": "list,form",
            "domain": [("partner_id", "=", self.partner_id.id), ("origin", "=", self.origin),
                       ("picking_type_id.code", "=", "outgoing")],
            'context': {'default_partner_id': self.partner_id.id, 'default_origin':self.origin,
                        'default_picking_type_id': picking_type.id}
        }
    def action_create_invoice(self):
        self.ensure_one()

        if not self.move_ids:
            raise UserError("No stock moves found to invoice.")

        if not self.date_done:
            raise UserError("Please validate transfer before creating invoice.")

        invoice_lines = []

        # days difference
        scheduled = self.scheduled_date.date() if self.scheduled_date else False
        consignment = self.env['consignment.handling'].search([('name', '=', self.origin)], limit=1)
        if not consignment:
            raise UserError("Consignment record not found for this picking.")
        entry = consignment.date.date()
        if not scheduled:
            raise UserError("Scheduled date is missing.")

        days = ((scheduled - entry).days)+1
        print(days)
        if days <= 0:
            days = 1

        # Find the Storage Fees product
        storage_product = self.env["product.product"].search([
            ("name", "=", "Storage Fees")
        ], limit=1)

        # Create it if it doesn't exist
        if not storage_product:
            storage_product = self.env["product.product"].create({
                "name": "Storage Fees",
                "type": "service",
                "list_price": 0.0,
            })

        invoice_lines = [
            (0, 0, {
                "product_id": storage_product.id,
                "name": f"Storage Charges ({self.total_cbm:.3f} CBM × {days} Days)",
                "quantity": self.total_cbm*days,
                "price_unit": consignment.price,
                "tax_ids": [],
            })
        ]

        invoice = self.env["account.move"].create({
            "move_type": "out_invoice",
            "partner_id": self.partner_id.id,
            "invoice_origin": self.bill_number,
            "invoice_line_ids": invoice_lines,
        })

        return {
            "type": "ir.actions.act_window",
            "name": "Invoice",
            "res_model": "account.move",
            "res_id": invoice.id,
            "view_mode": "form",
            "target": "current",
        }
