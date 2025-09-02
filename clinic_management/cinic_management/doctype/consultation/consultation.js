// Copyright (c) 2025, Sundar and contributors
// For license information, please see license.txt

frappe.ui.form.on("Consultation", {
    refresh(frm) {


        //-----------------------------------------------DashBoard---------------------------------------
        if (!frm.chart_area) {
            frm.chart_area = $('<div id="consultation-status-chart" style="min-height:300px; display:none;"></div>')
                .appendTo(frm.fields_dict["section_break_0"] ? frm.fields_dict["section_break_0"].wrapper : frm.wrapper);
        }

        function render_chart(data) {
            if (frm.chart) frm.chart.destroy();
            frm.chart = new frappe.Chart('#consultation-status-chart', {
                title: 'Consultation Status Overview',
                data: {
                    labels: data.labels,
                    datasets: [
                        {
                            name: 'Count',
                            values: data.values
                        }
                    ]
                },
                type: 'bar',
                height: 250,
                colors: ['#1e8449']
            });
        }

        frm.add_custom_button('Show Status Chart', function () {
            var chartDiv = $('#consultation-status-chart');
            if (chartDiv.is(':visible')) {
                chartDiv.hide();
                this.innerText = 'Show Status Chart';
            } else {
                chartDiv.show();
                frappe.call({
                    method: 'clinic_management.cinic_management.doctype.consultation.consultation.get_consultation_chart_data',
                    callback: function (r) {
                        if (r.message) {
                            render_chart(r.message);
                        }
                    }
                });
                this.innerText = 'Hide Status Chart';
            }
        });

        // ----------------------------------------Send to lab Button-------------------------------------
        if (!frm.is_new()) {
            let btn = frm.add_custom_button("Send to Lab", () => {
                frappe.call({
                    method: "clinic_management.cinic_management.doctype.lab_test.lab_test.create_labtest",
                    args: {
                        lab_rep: frm.doc.name
                    },
                    callback: function (r) {
                        if (r.message) {
                            frappe.msgprint("✔ Lab report has been sent successfully: " + r.message);
                            btn.hide();
                        }
                    }
                });
            });
        } else {
            frappe.throw("Please save your Diagnosis first");
        }


        // -----------------------------------------------Pharmacy Button----------------------------------------------
        frm.add_custom_button("Send to Pharmacy", () => {
            if (!frm.doc.__islocal) {
                frappe.call({
                    method: "clinic_management.cinic_management.doctype.pharmacy_sale.pharmacy_sale.create_pharmacy",
                    args: {
                        pharmacy_report: frm.doc.name
                    },
                    callback: function (r) {
                        console.log(r)
                        if (r.message) {
                            let link = `<a href="/app/pharmacy-sale/${r.message}" target="_blank"><b>${r.message}</b></a>`;
                            frappe.msgprint(`✔ Pharmacy report has been sent successfully: ${link}`)
                        }
                    }
                });
            } else {
                frappe.throw("Please save your Diagnosis first");
            }
        });


        //---------------------------------------------Speech to text-----------------------------------------


        frm.add_custom_button("🎤 Speak Prescription", async function () {
            try {

                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

                let mimeType = 'audio/webm';
                let ext = 'webm';


                if (MediaRecorder.isTypeSupported('audio/webm; codecs=opus')) {
                    mimeType = 'audio/webm; codecs=opus';
                    ext = 'webm';
                } else if (MediaRecorder.isTypeSupported('audio/webm')) {
                    mimeType = 'audio/webm';
                    ext = 'webm';
                } else if (MediaRecorder.isTypeSupported('audio/mp4')) {
                    mimeType = 'audio/mp4';
                    ext = 'mp4';
                } else {
                    frappe.msgprint("Your browser does not support audio recording.");
                    return;
                }

                const mediaRecorder = new MediaRecorder(stream, { mimeType });
                let chunks = [];


                const indicator = $('<div id="recording_indicator" style="width:15px;height:15px;border-radius:50%;background:red;margin-left:10px;animation:blink 1s infinite;"></div>');
                $('head').append('<style>@keyframes blink{0%{opacity:1}50%{opacity:0.5}100%{opacity:1}}</style>');
                frm.page.wrapper.append(indicator);

                mediaRecorder.ondataavailable = (e) => chunks.push(e.data);

                mediaRecorder.onstop = async () => {

                    stream.getTracks().forEach(track => track.stop());

                    $("#recording_indicator").remove();
                    frappe.show_alert({ message: "Recording stopped, processing...", indicator: "orange" });

                    const audioBlob = new Blob(chunks, { type: mimeType });
                    const reader = new FileReader();

                    reader.onloadend = async function () {
                        const base64Audio = reader.result.split(',')[1];

                        try {
                            frappe.show_alert({ message: " Processing audio...", indicator: "blue" });

                            const response = await frappe.call({
                                method: "clinic_management.cinic_management.api.pharmacy_speech.process_audio",
                                args: {
                                    file_data: base64Audio,
                                    filename: `audio.${ext}`,
                                    docname: frm.doc.name
                                }
                            });

                            if (response.message) {
                                frappe.show_alert({ message: "✔ Prescription processed!", indicator: "green" });
                                console.log("API Response:", response.message);


                                if (response.message.pharmacy_billing && response.message.pharmacy_billing.items) {
                                    const items = response.message.pharmacy_billing.items;


                                    frm.clear_table("medications");


                                    items.forEach(item => {
                                        const row = frm.add_child("medications");
                                        row.medicine_name = item.Item;
                                        row.quantity = parseInt(item.Quantity) || 1;
                                        row.frequency = "Once";
                                    });

                                    frm.refresh_field("medications");
                                    frappe.msgprint({
                                        title: "Speech Recognition Complete",
                                        message: `Added ${items.length} medications to the prescription.`,
                                        indicator: "green"
                                    });
                                } else {
                                    frappe.msgprint("No medications detected in the audio.");
                                }


                            } else {
                                frappe.msgprint(" No response from server.");
                            }
                        } catch (err) {
                            console.error("Full error:", err);
                            frappe.show_alert({ message: " Processing failed", indicator: "red" });
                            frappe.msgprint(" Server error: " + (err.message || err.exc || "Unknown error"));
                        }
                    };

                    reader.readAsDataURL(audioBlob);
                };


                mediaRecorder.start();
                frappe.show_alert({ message: "🎙️ Recording started (10 seconds)", indicator: "green" });


                setTimeout(() => {
                    if (mediaRecorder.state === 'recording') {
                        mediaRecorder.stop();
                    }
                }, 10000);

            } catch (err) {
                console.error("Microphone error:", err);
                frappe.msgprint("🎤 Mic access error: " + err.message);
            }
        });

        //-----------------------------------------------OCR Text----------------------------------------------

        if (frm.doc.medical_history) {
            frm.add_custom_button("OCR Text", () => {
                frappe.call({
                    method: "clinic_management.cinic_management.doctype.consultation.consultation.ocr_text",
                    args: {
                        docname: frm.doc.name
                    },
                    callback: function (r) {
                        if (r.mesage) {
                            frm.set_value("ocr_text", r.message);
                        }
                        else {
                            frappe.msgprint({
                                title: 'Success',
                                message: "✔ OCR Text created. Please refresh.",
                                indicator: 'green'
                            });
                        }

                    }
                })
            })
        }
    }
})



//------------------------------------------Child Quantity Caculation------------------------------------------
frappe.ui.form.on('Prescription Item Child', {
    frequency: function (frm, cdt, cdn) {
        calculate_quantity(cdt, cdn);
    },
    duration: function (frm, cdt, cdn) {
        calculate_quantity(cdt, cdn);
    }
});

function calculate_quantity(cdt, cdn) {
    let row = locals[cdt][cdn];
    let freq_map = {
        "Once": 1,
        "Twice": 2,
        "Thrice": 3
    };

    let freq_value = freq_map[row.frequency] || 0;
    let duration_days = row.duration || 0;

    row.quantity = freq_value * duration_days;

    frappe.model.set_value(cdt, cdn, "quantity", row.quantity);
}