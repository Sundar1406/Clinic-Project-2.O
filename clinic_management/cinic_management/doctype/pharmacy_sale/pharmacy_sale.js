// Copyright (c) 2025, Sundar and contributors
// For license information, please see license.txt
frappe.ui.form.on("Pharmacy Sale", {
    refresh(frm) {

        if (frm.is_new() || frm.doc.invoice_created) return;

        const btn = frm.add_custom_button(__("Add Invoice Bill"), () => {
            btn.prop("disabled", true).text(__("Creating..."));

            frappe.call({
                method: "clinic_management.cinic_management.doctype.invoice_bill.invoice_bill.create_pharmacy",
                args: { ph_sale: frm.doc.name },
                freeze: true,
                freeze_message: __("Creating Invoice Bill..."),
                callback: function (r) {
                    console.log(r)
                    if (r.exc) {
                        btn.prop("disabled", false).text(__("Add Invoice Bill"));
                        return;
                    }
                    frappe.msgprint("✔ Invoice Bill has been created: " + (r.message || ""));
                    btn.hide();
                    frm.save();
                }
            });
        });
    }
});