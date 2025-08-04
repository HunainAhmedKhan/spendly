/** @odoo-module **/

const { onMounted } = owl;
import { patch } from "@web/core/utils/patch";
import { ListRenderer } from "@web/views/list/list_renderer";

patch(ListRenderer.prototype, "arrow_key_in_list_view", {
    setup() {
        this._super();

        onMounted(() => {
            $('body').on('keyup', 'tbody td.o_data_cell textarea', event => this._onKeyUpCell(event))
            $('body').on('keyup', 'tbody td.o_data_cell input', event => this._onKeyUpCell(event))
        });
    },
    _onKeyUpCell(event) {
        var $input = $(event.currentTarget);
        var $siblings = $input.siblings('ul.ui-autocomplete');
        if ($siblings.length > 0) {
            return;
        }

        // arrow down
        if (event.which == 40 || event.which == 38) {
            var $td = $input.closest('td');
            var $tr = $td.parent();
            var $table = $tr.parent();
            var tr_index = $tr.index();
            var td_index = $td[0].cellIndex;

            var $list_row = $('tr.o_data_row', $table)

            if (event.which == 40 ) {
                var $row = $($list_row[tr_index + 1]);
            }
            else {
                var $row = $($list_row[tr_index - 1]);
            }

            $input.trigger('blur');
            var $next_td = $row.find('td').eq(td_index);
            if ($next_td.length > 0) {
                $next_td.trigger('click');
            }
            else {
                if (event.which == 40 ) {
                    var $row = $($list_row[0]);
                }
                else {
                    var $row = $($list_row[$list_row.length - 1]);
                }
                var $next_td = $row.find('td').eq(td_index);
                $next_td.trigger('click');
            }
        }
    }
});
