# Copyright (c) 2025, Sundar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class PharmacySale(Document):
    def validate(self):
        grand_total = 0
        for item in self.pharmacy_sale_item:
            item.total = (item.quantity or 0) * (item.rate or 0)
            grand_total += item.total
        self.total_amount = grand_total
#-----------------------------------------Child calculation for total---------------------------------------
    # def before_save(self):
    #     for row in self.pharmacy_sale_item:
    #         row.total =  (row.rate or 0) * (row.quantity or 0)
            
    #          self.grand_total = sum([d.total for d in self.items])
	
# --------------------------------fetching the data onsultation Doctype-----------------------------------
@frappe.whitelist()
def create_pharmacy(pharmacy_report):    
    medicine = frappe.get_doc("Consultation", pharmacy_report)
    
    med = frappe.new_doc("Pharmacy Sale")
    med.patient = medicine.patient_name
    med.med_number = medicine.med_number
    med.age = medicine.age
    med.doctor = medicine.doctor
    med.email = medicine.email
    
    for row in medicine.medications:
        item_row = med.append("pharmacy_sale_item",{})
        item_row.items = row.medicine_name 
        item_row.frequency = row.frequency
        item_row.duration_days = row.duration
        item_row.quantity = row.quantity
    med.insert()
    
    frappe.db.commit()
    
    return med.name



    




        

