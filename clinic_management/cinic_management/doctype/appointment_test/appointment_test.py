# Copyright (c) 2025, Sundar and contributors
# For license information, please see license.txt

import frappe
import requests
from frappe import _
import json
from datetime import datetime
from frappe.model.document import Document
from frappe.model.naming import make_autoname 
from frappe.utils import validate_email_address


class Appointmenttest(Document):
# ---------------------------------Auto Increment for Reg number-------------------------------
    def autoname(self):
        if not self.med_number:
            self.med_number = make_autoname("MED-NC.####")
            self.name = self.med_number
#--------------------------------Full name Validation-----------------------------
    def before_save(self):
        self.full_name = f'{self.first_name} {self.last_name or ""}'.strip()
        
        if self.available_doctors != 1:
            frappe.throw("Please check the box to confirm doctor availability and share medical history.")


#------------------------------------Email Validate-------------------------------
        if self.email:
            if not validate_email_address(self.email):
                frappe.throw("Please enter the valid email address")

      
# ----------------------------------Appointment test View Dashboard-----------------------------------------
@frappe.whitelist()
def appointment_chart():
    causes = [
        "Fever", "Cough, cold", "Body aches", "Weakness, tiredness", "Minor infections",
        "Diabetes", "Hypertension", "Thyroid issues", "Asthma/COPD", "Blood tests",
        "X-ray, MRI, CT scan", "ECG, ECHO", "Anxiety", "Depression",
        "Counseling or therapy sessions", "Pregnancy check-ups", "Irregular periods",
        "Menopause-related symptoms", "Annual physicals", "Cancer screening",
        "Blood pressure/diabetes screening", "Sprains", "Minor cuts", "Sudden fever",
        "Others..."
    ]
    
    counts = []
    for cause in causes:
        count = frappe.db.count("Appointment test", {"cause": cause})
        counts.append(count)

    return {
        "labels": causes,
        "values": counts
    }
#----------------------------------Geolocation mapping to Address------------------

@frappe.whitelist()
def fetch_address_from_location(select_your_location=None):
    try:
        if not select_your_location:
            lat = 10.8505
            lon = 78.6938
        else:
            mapdata = json.loads(select_your_location or '{}').get('features', [None])[0]
            if not mapdata or mapdata.get('geometry', {}).get('type') != 'Point':
                frappe.throw("Invalid location data.")

            lat = mapdata['geometry']['coordinates'][1]
            lon = mapdata['geometry']['coordinates'][0]

        url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}"
        headers = {'User-Agent': 'FrappeApp'}
        response = requests.get(url, headers=headers, timeout=5)

        if response.status_code == 200:
            data = response.json()
            return data.get('display_name', 'Unknown location')
        else:
            frappe.throw("Failed to fetch location data from OpenStreetMap.")

    except Exception:
        frappe.log_error(frappe.get_traceback(), "Reverse Geocode Error")
        frappe.throw("Something went wrong while fetching the address.")
        
#-------------------- Sending Email and Routing the appointment to Consultation --------------------
def on_submit(doc, method):
    if not doc.email:
        frappe.throw(f"No email found for appointment {doc.name}")

    pdf_data = frappe.get_print(
        "Appointment test",
        doc.name,
        print_format="Appointment Test",
        as_pdf=True
    )

    frappe.sendmail(
        recipients=[doc.email],
        subject=f"Appointment Confirmation - {doc.name}",
        message=frappe.render_template(
            "clinic_management/templates/email_template/email.html",
            {
                "full_name": doc.full_name,
                "cause": doc.cause,
                "select_appointment_day": doc.select_appointment_day,
                "time_from": doc.time_from,
                "time_to": doc.time_to,
                "fix_your_time": doc.fix_your_time
            }
        ),
        attachments=[{
            "fname": f"Appointment-{doc.name}.pdf",
            "fcontent": pdf_data
        }],
        delayed=False
    )
    create_consultation(patient_appointment=doc.name)

    frappe.msgprint(
        msg=f"✔ Your Appointment is Successfully Booked <b>{doc.full_name}</b>.",
        title="Success",
        indicator="green"
    )

# -------------------------Fetching the data from one doctype to Consultation Doctype---------------------
@frappe.whitelist(allow_guest=True)
def create_consultation(patient_appointment=None):
    appointment = frappe.get_doc("Appointment test", patient_appointment)
    
    consult_data = frappe.new_doc("Consultation")
    consult_data.appointment = appointment.name
    consult_data.med_number = appointment.med_number
    consult_data.patient_name = appointment.full_name
    consult_data.patient_dob = appointment.date_of_birth
    consult_data.gender = appointment.gender
    consult_data.medical_condition = appointment.cause
    consult_data.age = appointment.age
    consult_data.doctor = appointment.drs_for_cause
    consult_data.medical_history = appointment.medical_history
    consult_data.email = appointment.email

    
    consult_data.insert(ignore_permissions=True)
    
    frappe.db.commit()
    
    return consult_data.name

        


