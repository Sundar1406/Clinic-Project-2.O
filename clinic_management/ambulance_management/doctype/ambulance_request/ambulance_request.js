// Copyright (c) 2025, Sundar and contributors
// For license information, please see license.txt

frappe.ui.form.on("Ambulance Request", {
    distance(frm) {
        calculate_total(frm);
    },
    rate_per_km(frm) {
        calculate_total(frm);
    },
    base_fee(frm) {
        calculate_total(frm);
    }
});

function calculate_total(frm) {
    const base = frm.doc.base_fee || 0;
    const rate = frm.doc.rate_per_km || 0;
    const distance = frm.doc.distance || 0;

    const total = base + (rate * distance);
    frm.set_value("total_amount", total);
}
