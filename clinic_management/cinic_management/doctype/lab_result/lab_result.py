# Copyright (c) 2025, Sundar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class LabResult(Document):
	pass

@frappe.whitelist(allow_guest = True)
def test_result(test_res):
    
    result = frappe.get_doc("Lab Test", test_res)
    
    lab_test = frappe.new_doc("Lab Result")
    lab_test.med_number = result.med_number
    lab_test.patient_name = result.patient_name
    lab_test.test_type = result.test_type
    lab_test.required_by = result.requested_by
    lab_test.required_date = result.requested_date
    lab_test.drs_suggestion = result.drs_suggestion
    lab_test.result = result.result
    lab_test.insert(ignore_permissions = True)
    return lab_test.name
