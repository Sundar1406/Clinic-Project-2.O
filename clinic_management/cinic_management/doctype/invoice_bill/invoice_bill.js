// Copyright (c) 2025, Sundar and contributors
// For license information, please see license.txt
frappe.ui.form.on("Invoice Bill", {
    refresh(frm) {
        if (!frm.doc.payment_status) {
            frm.set_value("payment_status", frm.doc.payment_id ? "Paid" : "Unpaid");
        }

        //---------------------------- Razorpay --------------------------------
        if (!frm.doc.payment_id && frm.doc.total_amount > 0) {
            frm.add_custom_button('💸 Make Payment', function () {
                let amount_in_paise = (frm.doc.total_amount || 0) * 100;

                let options = {
                    key: "rzp_test_1DP5mmOlF5G5ag",
                    amount: amount_in_paise,
                    currency: "INR",
                    name: frm.doc.patient || "Hospital Billing",
                    description: "Invoice Bill Payment",
                    handler: function (response) {
                        frm.set_value("payment_id", response.razorpay_payment_id);
                        frm.set_value("payment_status", "Paid");
                        frm.set_value("payment_date", frappe.datetime.nowdate());

                        frm.save().then(() => {
                            frappe.msgprint({
                                title: "✔ Payment Successful",
                                message: `Payment ID: <b>${response.razorpay_payment_id}</b><br>Status set to <b>Paid</b>.`,
                                indicator: "green"
                            });
                            frm.reload_doc();
                        });
                    },
                    prefill: {
                        name: frm.doc.full_name || ((frm.doc.first_name || "") + " " + (frm.doc.last_name || "")) || "Unknown Patient",
                        email: frm.doc.email || "sundar@gmail.com",
                        contact: frm.doc.mobile_number || "9345069909"
                    },
                    theme: {
                        color: "#22ff00"
                    },
                    modal: {
                        ondismiss: function () {
                            frappe.msgprint("Payment popup closed.");
                        }
                    }
                };

                let rzp = new Razorpay(options);
                rzp.open();
            });
        }
    }
});
