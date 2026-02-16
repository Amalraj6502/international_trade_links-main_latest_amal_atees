/** @odoo-module */
import { ListController } from "@web/views/list/list_controller";
import { registry } from '@web/core/registry';
import { listView } from '@web/views/list/list_view';
export class TimesheetImport extends ListController {
   setup() {
       super.setup();
   }
   UploadTimesheetAction() {
       this.actionService.doAction({
          type: 'ir.actions.act_window',
          res_model: 'import.file',
          name:'Timesheet Upload',
          view_mode: 'form',
          view_type: 'form',
          views: [[false, 'form']],
          target: 'new',
          res_id: false,
      });
   }
}
registry.category("views").add("timesheet_upload", {
   ...listView,
   Controller: TimesheetImport,
   buttonTemplate: "trade_link_timesheet.ListView.Buttons",
});