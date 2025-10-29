# Copyright (c) 2025, Sundar and contributors
# For license information, please see license.txt

import frappe
import pytesseract
from PIL import Image
import os
from frappe.model.document import Document

class Consultation(Document):
    pass

# --------------------------------------------OCR--------------------------------------------
@frappe.whitelist()
def ocr_text(docname):
    consultation = frappe.get_doc("Consultation", docname)
    
    if not consultation.medical_history:
        frappe.throw("No medical history found for this consultation")
    
    try:
        file_path = frappe.get_site_path("public", consultation.medical_history.lstrip("/"))
        
        if not os.path.exists(file_path):
            frappe.throw(f"File Not Found: {file_path}")
        img = Image.open(file_path)
        if file_path.lower().endswith(".webp"):
            temp_path = file_path.replace(".webp", ".png")
            img.save(temp_path)
            img = Image.open(temp_path)
        
        text = pytesseract.image_to_string(img)
        
        consultation.ocr_text = text
        consultation.save(ignore_permissions=True)
        frappe.db.commit()
        return text
    
    except Exception as e:
        frappe.log_error(f"OCR Failed: {e}", "OCR Error")
        frappe.throw("This Image is not clear. So OCR Failed. Check the error log.")

# ---------------------------------------Dash Board-------------------------------------------
@frappe.whitelist()
def get_consultation_chart_data():
    statuses = ["Pending", "Completed", "Refer to lab"]
    data = []
 
    for status in statuses:
        count = frappe.db.count("Consultation", {"consultation_status": status})
        data.append(count)
 
    return {
        "labels": statuses,
        "values": data
    }
    
# # ----------------------------------List View Dashbord-----------------------------------------
@frappe.whitelist()
def get_consultation_chart_data():
    statuses = ["Pending", "Completed", "Refer to lab"]
    counts = []
 
    for status in statuses:
        count = frappe.db.count("Consultation", {"consultation_status": status})
        counts.append(count)
 
    return {
        "labels": statuses,
        "values": counts
    }
    
    


            

    
