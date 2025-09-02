// Copyright (c) 2025, Sundar and contributors
// For license information, please see license.txt

frappe.ui.form.on("Doctor Info", {
	refresh(frm) {
//---------------------------------To Hide the naming series after save -----------------------------------
        if(!frm.is_new()){
            frm.set_df_property('naming_series','hidden',1);
        }else{
            frm.set_df_property('naming_series','hidden',0);
        }
    }
});

