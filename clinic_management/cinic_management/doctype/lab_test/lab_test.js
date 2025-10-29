// Copyright (c) 2025, Sundar and contributors
// For license information, please see license.txt
frappe.ui.form.on("Lab Test", {
    refresh(frm) {
        frm.add_custom_button("Send to Dr", () => {
             if (frm.doc.status !== "Completed") {
                frappe.msgprint({
                    title: "Action Not Allowed",
                    message: "Please mark this Lab Test as <b>Completed</b> before sending it to the doctor.",
                    indicator: "red"
                });
                return; 
            }
            frappe.call({
                method: "clinic_management.cinic_management.doctype.lab_result.lab_result.test_result",
                args: {
                        test_res: frm.doc.name
                    },
                    callback: function(r) {
                        if (r.message) {
                            frappe.msgprint("✔ Your Test Results have been submitted: " + r.message);
                        }
                    }
                });
            });
        },
//-----------This a Lab Test status completed validation
    // status: function(frm) {
    //     if (frm.doc.status === "Completed" && !frm.doc.result) {
    //         frappe.throw("Please enter the test result before marking the status as Completed.");
    //     }
    // },

//-----------Lab Test Selection
    test(frm){
        const testPrice = {
            "Calcium Test": 270,
            "CBC Haemogram": 340,
            "Creatinine (Serum)": 270,
            "CRP (C-Reactive Protein)": 620,
            "Electrolytes (Serum)": 600,
            "ESR (Automated)": 200,
            "Fasting Blood Sugar (FBS)": 200,
            "HbA1c": 640,
            "Lipid Profile (Mini, Fasting)": 800,
            "Liver Function Test (Maxi)": 1600,
            "PT (Prothrombin Time)": 450,
            "Kidney Function Test (KFT)": 1250,
            "SGPT / ALT": 270,
            "Thyroid Profile – I": 600,
            "TSH (Ultrasensitive)": 400,
            "Urea (Serum)": 270,
            "Uric Acid (Serum)": 270,
            "Vitamin B12 (Cyanocobalamin)": 1250,
            "Vitamin D (25-Hydroxy)": 1800
        };
        let selectedTest = frm.doc.test;
        if (testPrice[selectedTest] !== undefined) {
            let price = testPrice[selectedTest];
            frm.set_value("rate", price);
        }
    }
});

