frappe.listview_settings["Consultation"] = {
  onload(listview) {
    //------------------------------Show Status Chart---------------------------------
    listview.page.add_inner_button(__('Show Status Chart'), () => {
      frappe.call({
        method: 'clinic_management.cinic_management.doctype.consultation.consultation.get_consultation_chart_data',
        callback(r) {
          if (r.message) show_chart_dialog(r.message);
        }
      });
    });
  }
};

                                                                                                            

function show_chart_dialog(data) {
    let d = new frappe.ui.Dialog({
        title: 'Consultation Status Overview',
        size: 'large',
        fields: [
            {
                fieldtype: 'HTML',
                fieldname: 'chart_area',
                label: 'Chart'
            }
        ]
    });

    d.show();

    new frappe.Chart(d.fields_dict.chart_area.$wrapper[0], {
        title: "Consultation Status",
        data: {
            labels: [
                "Pending Appointments",
                "Waiting for Lab Report",
                "Send To Pharmacy"
            ],
            datasets: [
                {
                    name: "Count",
                    values: data.values  
                }
            ]
        },
        type: 'bar',   
        height: 250,
        colors: ['#2e86c1']
    });
}
