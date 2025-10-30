frappe.listview_settings["Appointment test"] = {

    
    
    onload: function(listview) {
        listview.page.add_inner_button(__('Show Cause Chart'), function() {
            frappe.call({
                method: 'clinic_management.cinic_management.doctype.appointment_test.appointment_test.appointment_chart',
                callback: function(r) {
                    if (r.message) {
                        chart_dialog(r.message);
                    }
                }
            });
        });
    }
};

function chart_dialog(data) {
    let d = new frappe.ui.Dialog({
        title: 'Appointment Causes Overview',
        size: 'large',
        fields: [{
            fieldtype: 'HTML',
            fieldname: 'chart_area',
            label: 'Chart'
        }]
    });

    d.show();

    let chart = new frappe.Chart(d.fields_dict.chart_area.$wrapper[0], {
        title: "Consultation Causes",
        data: {
            labels: data.labels,
            datasets: [
                {
                    name: "Count",
                    values: data.values
                }
            ]
        },
        type: 'line',  
        height: 250,
        colors: ['#f39c12']
    });
    $(d.fields_dict.chart_area.$wrapper[0]).find('svg').css({
        'filter': 'drop-shadow(3px 3px 5px rgba(243, 156, 18, 0.5))'
    });
}
