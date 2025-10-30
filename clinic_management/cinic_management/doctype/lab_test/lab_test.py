# Copyright (c) 2025, Sundar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class LabTest(Document):
    pass
    # def before_save(self):
    #     if self.status != "Completed":
    #         frappe.throw("Before sending it to the doctor, set the status to Completed.")


@frappe.whitelist()
def create_labtest(lab_rep):
    
    consult = frappe.get_doc("Consultation", lab_rep)
    
    lab_test = frappe.new_doc("Lab Test")
    lab_test.patient_name = consult.patient_name
    lab_test.med_number = consult.med_number
    lab_test.test_type = consult.test_type
    lab_test.age = consult.age
    lab_test.requested_by = consult.doctor
    lab_test.drs_suggestion = consult.suggestion
    lab_test.requested_date = consult.required_date
    lab_test.result = "NovaCare Hospital"
  
    
    lab_test.insert()
    
    return lab_test.name



#-----------------------------------Unfill result Validation-------------------------------------------
    # def before_save(self):
    #     if self.status == "Completed" and not self.result:
    #         frappe.throw("Please enter the test result before the status is Completed")
