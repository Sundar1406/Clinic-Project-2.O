frappe.listview_settings['Doctor Info'] = {
    onload(listview) {
        listview.page.add_inner_button(__('Doctor Count'), () => {
            frappe.call({
                method: 'clinic_management.cinic_management.doctype.doctor_info.doctor_info.get_doctor_shift_counts',
                callback: function (r) {
                    if (r.message) {
                        frappe.msgprint(`
                            <b>Doctor Counts</b><br>
                            Total Doctors: ${r.message.total_dr}
                        `);
                    }
                }
            });
        });
    }
};
