// Copyright (c) 2025, Sundar and contributors
// For license information, please see license.txt

frappe.query_reports["Appointment Report"] = {
	"filters": [
		{
			"fieldname":"med_number",
			"label":__("Med Number"),
			"fieldtype":"Data",
			"width":300,
		},
		{
			"fieldname":"full_name",
			"label":__("Full Name"),
			"fieldtype":"Data",
			"width":300,
		},
		{
			"fieldname":"mobile_number",
			"label":__("Mobile Number"),
			"fieldtype":"Data",
			"width":300,
		},
		{
			"fieldname":"gender",
			"label":__("Gender"),
			"fieldtype":"Select",
			"options":['','Male','Female','Other'],
			"width":300,
		},
		{
			"fieldname":"drs_for_cause",
			"label":__("Cause"),
			"fieldtype":"Data",
			"width":300,
		}
	]
};
