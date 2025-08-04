odoo.define('label_zebra_printer.qweb_action_manager', function(require) {
    'use strict';

    const { download } = require ("@web/core/network/download");
    const {makeContext} = require("@web/core/context");
    const {KeepLast} = require("@web/core/utils/concurrency");
    const {registry} = require("@web/core/registry");
    const {Component, hooks, tags} = owl;
    const {patch} = require("@web/core/utils/patch");
    const {ActionContainer} = require("@web/webclient/actions/action_container");

    const actionRegistry = registry.category("actions");
    var core = require("web.core");
    var controller_url = null;
    var wkhtmltopdf_state;
    var action_model = null;
    var active_ids = null;
    var session = require('web.session');
    var company_id = session.company_id;
    var print_copies = 1;
    var printer_type = 'zpl'
    var rpc = require('web.rpc');
        var ajax = require('web.ajax');
    const _t = core._t;

    // regex that matches context keys not to forward from an action to another
    const CTX_KEY_REGEX = /^(?:(?:default_|search_default_|show_).+|.+_view_ref|group_by|group_by_no_leaf|active_id|active_ids|orderedBy)$/;

    function _getReportUrl(action, type) {
        let url = `/report/${type}/${action.report_name}`;
        const actionContext = action.context || {};
        if (action.data && JSON.stringify(action.data) !== "{}") {
            // build a query string with `action.data` (it's the place where reports
            // using a wizard to customize the output traditionally put their options)
            const options = encodeURIComponent(JSON.stringify(action.data));
            const context = encodeURIComponent(JSON.stringify(actionContext));
            url += `?options=${options}&context=${context}`;
        } else {
            if (actionContext.active_ids) {
                url += `/${actionContext.active_ids.join(",")}`;
            }
            else if (active_ids){
                url += `/${active_ids.join(",")}`;
            }
            if (type === "html") {
                const context = encodeURIComponent(JSON.stringify(env.services.user.context));
                url += `?context=${context}`;
            }
        }
        return url;
    }

    const link =
        '<br><br><a href="http://wkhtmltopdf.org/" target="_blank">wkhtmltopdf.org</a>';
    const WKHTMLTOPDF_MESSAGES = {
        broken:
            _t(
                "Your installation of Wkhtmltopdf seems to be broken. The report will be shown " +
                    "in html."
            ) + link,
        install:
            _t(
                "Unable to find Wkhtmltopdf on this system. The report will be shown in " +
                    "html."
            ) + link,
        upgrade:
            _t(
                "You should upgrade your version of Wkhtmltopdf to at least 0.12.0 in order to " +
                    "get a correct display of headers and footers as well as support for " +
                    "table-breaking between pages."
            ) + link,
        workers: _t(
            "You need to start Odoo with at least two workers to print a pdf version of " +
                "the reports."
        ),
    };

    let actionCache = {};
    patch(ActionContainer.prototype, "label_zebra_printer.action_service", {
        setup() {
            this._super();
            const env = this.env;
            const keepLast = new KeepLast();
            // only check the wkhtmltopdf state once, so keep the rpc promise
            let wkhtmltopdfStateProm;
            env.bus.on("CLEAR-CACHES", null, () => {
                actionCache = {};
            });
            async function _loadAction(actionRequest, context = {}) {
                if (
                    typeof actionRequest === "string" &&
                    actionRegistry.contains(actionRequest)
                ) {
                    // actionRequest is a key in the actionRegistry
                    return {
                        target: "current",
                        tag: actionRequest,
                        type: "ir.actions.client",
                    };
                }

                if (
                    typeof actionRequest === "string" ||
                    typeof actionRequest === "number"
                ) {
                    // actionRequest is an id or an xmlid
                    const additional_context = {
                        active_id: context.active_id,
                        active_ids: context.active_ids,
                        active_model: context.active_model,
                    };
                    const key = `${JSON.stringify(actionRequest)},${JSON.stringify(
                        additional_context
                    )}`;
                    if (!actionCache[key]) {
                        actionCache[key] = env.services.rpc("/web/action/load", {
                            action_id: actionRequest,
                            additional_context,
                        });
                    }
                    const action = await actionCache[key];
                    if (!action) {
                        return {
                            type: "ir.actions.client",
                            tag: "invalid_action",
                            id: actionRequest,
                        };
                    }
                    return Object.assign({}, action);
                }

                // actionRequest is an object describing the action
                return actionRequest;
            }
            async function _triggerDownload(action, options, type) {
                const url = _getReportUrl(action, type);
                env.services.ui.block();
                try {
                    await download({
                        url: "/report/download",
                        data: {
                            data: JSON.stringify([url, action.report_type]),
                            context: JSON.stringify(env.services.user.context),
                        },
                    });
                } finally {
                    env.services.ui.unblock();
                }
                const onClose = options.onClose;
                if (action.close_on_report_download) {
                    return doAction({ type: "ir.actions.act_window_close" }, { onClose });
                } else if (onClose) {
                    onClose();
                }
            }
            async function _executeReportAction(action, options) {
                var txt_t;
                var person = null;
                var is_zebra_print = false
                $("#myModalpopup").remove();
                action_model = options.additionalContext.active_model;
                active_ids = options.additionalContext.active_ids;
                var model_popup = 
                    '<div class="modal fade" id="myModalpopup" role="dialog" style="display: none;" aria-hidden="true">'+
                    '<div class="modal-dialog modal-sm">'+
                        '<div class="modal-content">'+
                            '<div class="modal-header">'+
                              '<h4 class="modal-title">No Of Copies</h4>'+
                              '<button type="button" class="close" data-bs-dismiss="modal">&times;</button>'+
                            '</div>'+
                            '<div class="modal-body">'+
                              '<input type="number" name="copies_count" value="1">'+
                            '</div>'+
                            '<div class="modal-footer">'+
                              '<button type="button" class="btn btn-default" data-bs-dismiss="modal">Close</button>'+
                              '<button type="button" class="btn btn-default pull-right copies_text_in" data-bs-dismiss="modal">OK</button>'+
                            '</div>'+
                          '</div>'+
                        '</div>'+
                      '</div>'+
                    '</div>'
                    $('body').append(model_popup);
                if (action.xml_id !== undefined){
                    if (action.xml_id === 'label_zebra_printer.report_shipment_label' || action.xml_id === 'stock.action_report_location_barcode') {
                        is_zebra_print = true;
                    } 
                }
                if (is_zebra_print == true) {
                    $("#myModalpopup").modal('show');
                    $('#myModalpopup').on('click', '.copies_text_in', function() {
                            var input_val = $("input[name='copies_count']").val()
                            person = input_val;
                            if (person == null || person == "") {
                                txt_t = "Cancelled copies";
                                return false;
                            }
                            else {
                                    if(parseInt(person)){
                                        print_copies = person;
                                        const url = _getReportUrl(action, 'pdf');
                                        controller_url = url;
                                        // action_model = action.context.active_model;
                                        return startConnection();
                                    }
                                    else{
                                        return false;
                                    }
                                }
                        });
                    return $.Deferred().reject();
                }
                else{
                    const handlers = registry.category("ir.actions.report handlers").getAll();
                    for (const handler of handlers) {
                        const result = await handler(action, options, env);
                        if (result) {
                            return result;
                        }
                    }
                    if (action.report_type === "qweb-html") {
                        return _executeReportClientAction(action, options);
                    } else if (action.report_type === "qweb-pdf") {
                        // check the state of wkhtmltopdf before proceeding
                        if (!wkhtmltopdfStateProm) {
                            wkhtmltopdfStateProm = env.services.rpc("/report/check_wkhtmltopdf");
                        }
                        const state = await wkhtmltopdfStateProm;
                        // display a notification according to wkhtmltopdf's state
                        if (state in WKHTMLTOPDF_MESSAGES) {
                            env.services.notification.add(WKHTMLTOPDF_MESSAGES[state], {
                                sticky: true,
                                title: env._t("Report"),
                            });
                        }
                        if (state === "upgrade" || state === "ok") {
                            // trigger the download of the PDF report
                            return _triggerDownload(action, options, "pdf");
                        } else {
                            // open the report in the client action if generating the PDF is not possible
                            return _executeReportClientAction(action, options);
                        }
                    } else if (action.report_type === "qweb-text") {
                        return _triggerDownload(action, options, "text");
                    } else {
                        console.error(
                            `The ActionManager can't handle reports of type ${action.report_type}`,
                            action
                        );
                    }
                }
            }
            const _super_do_action = env.services.action.doAction;
            env.services.action.doAction = async function (
                actionRequest,
                options = {}
            ) {
                const actionProm = _loadAction(
                    actionRequest,
                    options.additionalContext
                );
                let action = await keepLast.add(actionProm);
                if (
                    action.type === "ir.actions.report" &&
                    action.report_type === "qweb-pdf"
                ) {
                    return _executeReportAction(action, options);
                } else {
                    _super_do_action(actionRequest, options);
                }
            };
            const _super_doActionButton = env.services.action.doActionButton;
                env.services.action.doActionButton = async function (
                    params
                ) {
                    let action;
                    const context = makeContext([params.context, params.buttonContext]);
                    if (params.special) {
                        action = { type: "ir.actions.act_window_close", infos: { special: true } };
                    } else if (params.type === "object") {
                        // call a Python Object method, which may return an action to execute
                        let args = params.resId ? [[params.resId]] : [params.resIds];
                        if (params.args) {
                            let additionalArgs;
                            try {
                                // warning: quotes and double quotes problem due to json and xml clash
                                // maybe we should force escaping in xml or do a better parse of the args array
                                additionalArgs = JSON.parse(params.args.replace(/'/g, '"'));
                            } catch (e) {
                                browser.console.error("Could not JSON.parse arguments", params.args);
                            }
                            args = args.concat(additionalArgs);
                        }
                        const callProm = env.services.rpc("/web/dataset/call_button", {
                            args,
                            kwargs: { context },
                            method: params.name,
                            model: params.resModel,
                        });
                        action = await keepLast.add(callProm);
                        action =
                            action && typeof action === "object"
                                ? action
                                : { type: "ir.actions.act_window_close" };
                    } else if (params.type === "action") {
                        // execute a given action, so load it first
                        context.active_id = params.resId || null;
                        context.active_ids = params.resIds;
                        context.active_model = params.resModel;
                        action = await keepLast.add(_loadAction(params.name, context));
                    } else {
                        throw new InvalidButtonParamsError("Missing type for doActionButton request");
                    }
                    if (action.type != "ir.actions.report"){
                        let currentCtx = {};
                        for (const key in params.context) {
                            if (key.match(CTX_KEY_REGEX) === null) {
                                currentCtx[key] = params.context[key];
                            }
                        }
                        const activeCtx = { active_model: params.resModel };
                        if (params.resId) {
                            activeCtx.active_id = params.resId;
                            activeCtx.active_ids = [params.resId];
                        }
                        action.context = makeContext([currentCtx, params.buttonContext, activeCtx, action.context]);
                        // in case an effect is returned from python and there is already an effect
                        // attribute on the button, the priority is given to the button attribute
                        const effect = params.effect ? evaluateExpr(params.effect) : action.effect;
                        const options = { onClose: params.onClose };
                        env.services.action.doAction(action, options);
                        if (params.close) {
                            await _executeCloseAction();
                        }
                        if (effect) {
                            env.services.effect.add(effect);
                        }
                    }
                    else{
                        if (action.context.active_model === 'product.template'|| action.context.active_model === 'product.product')
                        {
                            controller_url = `/report/pdf/${action.report_name}/${action.context.active_ids}/`;
                            action_model = action.context.active_model;
                            var txt_t;
                            var person = null;
                            var is_zebra_print = false
                            $("#myModalpopup").remove();
                            var model_popup = 
                                '<div class="modal fade" id="myModalpopup" role="dialog" style="display: none;" aria-hidden="true">'+
                                '<div class="modal-dialog modal-sm">'+
                                    '<div class="modal-content">'+
                                        '<div class="modal-header">'+
                                          '<h4 class="modal-title">No Of Copies</h4>'+
                                          '<button type="button" class="close" data-bs-dismiss="modal">&times;</button>'+
                                        '</div>'+
                                        '<div class="modal-body">'+
                                          '<input type="number" name="copies_count" value="1">'+
                                        '</div>'+
                                        '<div class="modal-footer">'+
                                          '<button type="button" class="btn btn-default" data-bs-dismiss="modal">Close</button>'+
                                          '<button type="button" class="btn btn-default pull-right copies_text_in" data-bs-dismiss="modal">OK</button>'+
                                        '</div>'+
                                      '</div>'+
                                    '</div>'+
                                  '</div>'+
                                '</div>'
                                $('body').append(model_popup);

                            $("#myModalpopup").modal('show');
                            $('#myModalpopup').on('click', '.copies_text_in', function() {
                                    var input_val = $("input[name='copies_count']").val()
                                    person = input_val;
                                    if (person == null || person == "") {
                                        txt_t = "Cancelled copies";
                                        return false;
                                    }
                                    else {
                                            if(parseInt(person)){
                                                print_copies = person;
                                                return startConnection();
                                            }
                                            else{
                                                return false;
                                            }
                                        }
                                });
                            return $.Deferred().reject();
                        }
                        else{
                            return _super_doActionButton(params)
                        }
                        
                    }
                };
        },
    });
    var qzVersion = 0;


    function findVersion() {
        qz.api.getVersion().then(function(data) {
            qzVersion = data;
        });
    }

    function startConnection(config) {
        qz.security.setCertificatePromise(function(resolve, reject) {
            $.ajax("/label_zebra_printer/static/src/lib/digital-certificate.txt").then(resolve, reject);
        });

        // In This Method You can sign signature using privateKey
        // qz.security.setSignaturePromise(function(toSign) {
        //     return function(resolve, reject) {
        //         try {
        //             var pk = new RSAKey();
        //             pk.readPrivateKeyFromPEMString(strip(privateKey));
        //             var hex = pk.signString(toSign, 'sha1');
        //             resolve(stob64(hextorstr(hex)));
        //         } catch (err) {
        //             reject(err);
        //         }
        //     };
        // });

        function strip(key) {
            if (key.indexOf('-----') !== -1) {
                return key.split('-----')[2].replace(/\r?\n|\r/g, '');
            }
        }

        if (!qz.websocket.isActive()) {
            qz.websocket.connect(config).then(function() {
                findVersion();
                findPrinters();
            });
        } else {
        }
    }

    function findPrinters() {
            if (action_model == 'stock.picking')
            {
                rpc.query({
                    model: 'res.company',
                    method: 'read',
                    args: [[company_id], []],
                }).then(function(company) {
                    printer_type = company[0].printer_type
                    qz.printers.find(company[0].shipping_printer).then(function(data) {
                         setPrinter(data);
                     }).catch(function(err) {
                    });
                });
            }
            else if (action_model == 'stock.location')
            {
                rpc.query({
                    model: 'res.company',
                    method: 'read',
                    args: [[company_id], []],
                }).then(function(company) {
                    printer_type = company[0].printer_type
                    qz.printers.find(company[0].location_printer).then(function(data) {
                         setPrinter(data);
                     }).catch(function(err) {
                    });
                });
            }
            else
            {
                rpc.query({
                    model: 'res.company',
                    method: 'read',
                    args: [[company_id], []],
                }).then(function(company) {
                    printer_type = company[0].printer_type
                    qz.printers.find(company[0].product_printer).then(function(data) {
                         setPrinter(data);
                     }).catch(function(err) {
                    });
                });
            }
       }

    function setPrinter(printer) {
        var cf = getUpdatedConfig();
        cf.setPrinter(printer);
        if (typeof printer === 'object' && printer.name == undefined) {
            var shown;
            if (printer.file != undefined) {
                shown = "<em>FILE:</em> " + printer.file;
            }
            if (printer.host != undefined) {
                shown = "<em>HOST:</em> " + printer.host + ":" + printer.port;
            }
        } else {
            if (printer.name != undefined) {
                printer = printer.name;
            }

            if (printer == undefined) {
                printer = 'NONE';
            }
            if (action_model == 'stock.picking') {
                print_picking_label();
            }
            else if (action_model == 'stock.location'){
                print_location_label();
            }
            else {
                print_product_label();
            }
        }
    }
    /// QZ Config ///
    var cfg = null;

    function getUpdatedConfig() {
        if (cfg == null) {
            cfg = qz.configs.create(null);
        }

        cfg.reconfigure({
            copies: print_copies,
        });
        return cfg
    }

    function print_product_label() {
        ajax.jsonRpc("/zebra" + controller_url, 'call', {})
            .then(function(res_data) {
                var config = getUpdatedConfig();
                var width = 1.25;
                var height = 1;
                rpc.query({
                    model: 'res.company',
                    method: 'read',
                    args: [[company_id], []],
                }).then(function(company) {
                    height = company[0].product_height
                    width = company[0].product_width
                });
                config.reconfigure({
                    size: {'width': width, 'height': height},
                });
                var printdatas = [];
                res_data.data.forEach(function(product) {
                    if (printer_type == 'zpl'){
                        var printData =
                            [
                                 '^XA',
                                 '^FT15,40^A0N,20,25^FD'+product.company+'^FS',
                                '^FO5,45^GB700,3,3^FS',
                                '^FT30,70^A0N,20,17^FD'+product.name.slice(0,29)+'^FS',
                                
                                '^FT30,90^A0N,20,17^FD'+product.name.slice(29,59)+'^FS',
           
                                '^BY1,20,40',
                               
                                '^FO60,100^BC^A0N,20,22^FD'+product.barcode+'^FS',
                    
                                '^FT80,195^A0N,35,30^FD'+product.currency+" "+product.price.toFixed(3)+'^FS',
                                
                             
                                '^XZ',
                            ];
                    }
                    else{
                        var printData =
                            [
                                '\nN\n',
                                'q609\n',
                                'Q203,26\n',
                                'D7\n',
                                'A190,10,0,3,1,1,N,"'+product.name+'"\n',
                                'B190,60,0,1,1,2,60,B,"'+product.barcode+'"\n',
                                '\nP1,1\n'
                            ];
                    }
                    printdatas.push(printData);
                });
                    qz.print(config, printdatas).catch(function(e) {});

            }).then(function() {
                location.reload();
            });
    }

    function print_picking_label() {
        ajax.jsonRpc("/zebra" + controller_url, 'call', {})
            .then(function(res_data) {
                var config = getUpdatedConfig();
                var width = 1.25;
                var height = 1;
                rpc.query({
                    model: 'res.company',
                    method: 'read',
                    args: [[company_id], []],
                }).then(function(company) {
                    height = company[0].shipping_height
                    width = company[0].shipping_width
                });
                config.reconfigure({
                    size: {'width': width, 'height': height},
                });
                res_data.data.forEach(function(picking) {
                    if (printer_type == 'zpl'){
                        var printData =
                            [
                                '^XA',
                                '^CF0,40',
                                '^BY2,20,50',
                                '^FO20,25^BC^FD'+picking.label+'^FS',
                                '^XZ',
                            ];
                    }
                    else{
                        var printData =
                            [
                                '\nN\n',
                                'q609\n',
                                'Q203,26\n',
                                'B190,10,0,1,1,2,60,B,"'+picking.label+'"\n',
                                '\nP1,1\n'
                            ];
                    }
                    qz.print(config, printData).catch(function(e) {});
                });

            }).then(function() {
                location.reload();
            });
    }
    function print_location_label() {
        ajax.jsonRpc("/zebra" + controller_url, 'call', {})
            .then(function(res_data) {
                var config = getUpdatedConfig();
                var width = 1.25;
                var height = 1;
                rpc.query({
                    model: 'res.company',
                    method: 'read',
                    args: [[company_id], []],
                }).then(function(company) {
                    height = company[0].location_height
                    width = company[0].location_width
                });
                config.reconfigure({
                    size: {'width': width, 'height': height},
                });
                res_data.data.forEach(function(stlocation) {;
                    if (printer_type == 'zpl'){
                        var printData =
                            [
                                '^XA',
                                '^CF0,130',
                                '^FO100,120^FD'+stlocation.name+'^FS',
                                '^BY2,20,120',
                                '^FO250,250^BC^FD'+stlocation.barcode+'^FS',
                                '^XZ',
                            ];
                    }
                    else{
                        var printData =
                            [
                                '\nN\n',
                                'q609\n',
                                'Q203,26\n',
                                'D7\n',
                                'A190,10,0,3,1,1,N,"'+stlocation.name+'"\n',
                                'B190,60,0,1,1,2,60,B,"'+stlocation.barcode+'"\n',
                                '\nP1,1\n'
                            ];
                    }
                    qz.print(config, printData).catch(function(e) {});
                    });

            }).then(function() {
                location.reload();
            });
    }
});
