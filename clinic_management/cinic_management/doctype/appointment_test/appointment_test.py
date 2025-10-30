import json
import requests
import frappe  
from frappe import _
from frappe.model.document import Document
from frappe.model.naming import make_autoname
from frappe.utils import validate_email_address


class Appointmenttest (Document):
    # --------------------------------- Auto Increment for Reg number -------------------------------
    def autoname(self):
        if not self.med_number:
            self.med_number = make_autoname("MED-NC.####")
            # self.name = self.med_number
            
    # -------------------------------- Full name & basic validations --------------------------------
    def before_save(self):
        self.full_name = f"{self.first_name} {self.last_name or ''}".strip()

        if self.available_doctors != 1:
            frappe.throw(
                _("Please check the box to confirm doctor availability and share medical history.")
            )

        if self.email and not validate_email_address(self.email):
            frappe.throw(_("Please enter a valid email address"))

    # -------------------------------- Send email + create Consultation on submit -------------------
    def on_submit(self):
        if not self.email:
            frappe.throw(_("No email found for appointment {0}").format(self.name))

        # PDF of the appointment
        pdf_data = frappe.get_print(
            "Appointment test",
            self.name,
            print_format="Appointment Test",
            as_pdf=True,
        )
        
        # Send email
        frappe.sendmail(
            recipients=[self.email],
            subject=f"Appointment Confirmation - {self.name}",
            message=frappe.render_template(
                "clinic_management/templates/email_template/email.html",
                {
                    "full_name": self.full_name,
                    "cause": self.cause,
                    "select_appointment_day": self.select_appointment_day,
                    "time_from": self.time_from,
                    "time_to": self.time_to,
                    "fix_your_time": self.fix_your_time,
                },
            ),
            attachments=[{"fname": f"Appointment-{self.name}.pdf", "fcontent": pdf_data}],
            delayed=False, #for sending the eamil faster then the notification doctype
        )

        # Avoid duplicate Consultation for same appointment
        existing = frappe.db.exists("Consultation", {"appointment": self.med_number})
        if existing:
            frappe.msgprint(
                msg=_("Consultation already exists: <b>{0}</b>").format(existing),
                title=_("Info"),
                indicator="green"
            )
            return existing

        # Create Consultation
        consult = frappe.new_doc("Consultation")
        consult.appointment = self.name
        consult.med_number = self.med_number
        consult.patient_name = self.full_name
        consult.patient_dob = self.date_of_birth
        consult.gender = self.gender
        consult.medical_condition = self.cause
        consult.age = self.age
        consult.doctor = self.drs_for_cause
        consult.medical_history = self.medical_history
        consult.email = self.email
        consult.insert()
        frappe.db.commit()
        frappe.msgprint(
            msg=_("✔ Your Appointment is Successfully Booked <b>{0}</b>. "
                  "Consultation Created: <b>{1}</b>").format(self.full_name, consult.name),
            title=_("Success"),
            indicator="green",
        )

        return consult.name


# ---------------------------------- Appointment test View Dashboard -----------------------------------------
@frappe.whitelist()
def appointment_chart():
    causes = [
        "Fever", "Cough, cold", "Body aches", "Weakness, tiredness", "Minor infections",
        "Diabetes", "Hypertension", "Thyroid issues", "Asthma/COPD", "Blood tests",
        "X-ray, MRI, CT scan", "ECG, ECHO", "Anxiety", "Depression",
        "Counseling or therapy sessions", "Pregnancy check-ups", "Irregular periods",
        "Menopause-related symptoms", "Annual physicals", "Cancer screening",
        "Blood pressure/diabetes screening", "Sprains", "Minor cuts", "Sudden fever",
        "Others...",
    ]

    counts = [frappe.db.count("Appointment test", {"cause": cause}) for cause in causes]
    return {"labels": causes, "values": counts}











































# # Copyright (c) 2025, Sundar and contributors
# # For license information, please see license.txt
# import json
# import requests
# import frappe  
# from frappe import _
# from frappe.model.document import Document
# from frappe.model.naming import make_autoname
# from frappe.utils import validate_email_address


# class Appointmenttest (Document):
#     # --------------------------------- Auto Increment for Reg number -------------------------------
#     def autoname(self):
#         if not self.med_number:
#             self.med_number = make_autoname("MED-NC.####")
#             # self.name = self.med_number
            
#     # -------------------------------- Full name & basic validations --------------------------------
#     def before_save(self):
#         self.full_name = f"{self.first_name} {self.last_name or ''}".strip()

#         if self.available_doctors != 1:
#             frappe.throw(
#                 _("Please check the box to confirm doctor availability and share medical history.")
#             )

#         if self.email and not validate_email_address(self.email):
#             frappe.throw(_("Please enter a valid email address"))

#     # -------------------------------- Send email + create Consultation on submit -------------------
#     def on_submit(self):
#         if not self.email:
#             frappe.throw(_("No email found for appointment {0}").format(self.name))

#         # Avoid duplicate Consultation for same appointment
#         existing = frappe.db.exists("Consultation", {"appointment": self.med_number})
#         if existing:
#             frappe.msgprint(
#                 msg=_("Consultation already exists: <b>{0}</b>").format(existing),
#                 title=_("Info"),
#                 indicator="green"
#             )
#             return existing

#         # Create Consultation
#         consult = frappe.new_doc("Consultation")
#         consult.appointment = self.name
#         consult.med_number = self.med_number
#         consult.patient_name = self.full_name
#         consult.patient_dob = self.date_of_birth
#         consult.gender = self.gender
#         consult.medical_condition = self.cause
#         consult.age = self.age
#         consult.doctor = self.drs_for_cause
#         consult.medical_history = self.medical_history
#         consult.email = self.email
#         consult.insert()
#         frappe.db.commit()
        
#         # Enqueue email sending as background job
#         frappe.enqueue(
#             method="clinic_management.cinic_management.doctype.appointment_test.appointment_test.send_appointment_email",
#             queue="long",
#             timeout=300,
#             is_async=True,
#             appointment_name=self.name,
#             email=self.email,
#             full_name=self.full_name,
#             cause=self.cause,
#             select_appointment_day=self.select_appointment_day,
#             time_from=self.time_from,
#             time_to=self.time_to,
#             fix_your_time=self.fix_your_time,
#         )
        
#         frappe.msgprint(
#             msg=_("✔ Your Appointment is Successfully Booked <b>{0}</b>. "
#                   "Consultation Created: <b>{1}</b>. Email will be sent shortly.").format(self.full_name, consult.name),
#             title=_("Success"),
#             indicator="green",
#         )

#         return consult.name


# # ---------------------------------- Background Email Function -----------------------------------------
# def send_appointment_email(appointment_name, email, full_name, cause, select_appointment_day, 
#                           time_from, time_to, fix_your_time):
#     """Background job to send appointment confirmation email"""
#     try:
#         # Generate PDF
#         pdf_data = frappe.get_print(
#             "Appointment test",
#             appointment_name,
#             print_format="Appointment Test",
#             as_pdf=True,
#         )
        
#         # Send email
#         frappe.sendmail(
#             recipients=[email],
#             subject=f"Appointment Confirmation - {appointment_name}",
#             message=frappe.render_template(
#                 "clinic_management/templates/email_template/email.html",
#                 {
#                     "full_name": full_name,
#                     "cause": cause,
#                     "select_appointment_day": select_appointment_day,
#                     "time_from": time_from,
#                     "time_to": time_to,
#                     "fix_your_time": fix_your_time,
#                 },
#             ),
#             attachments=[{"fname": f"Appointment-{appointment_name}.pdf", "fcontent": pdf_data}],
#             delayed=False,
#         )
        
#         frappe.logger().info(f"Appointment email sent successfully to {email}")
        
#     except Exception as e:
#         frappe.log_error(
#             message=frappe.get_traceback(),
#             title=f"Appointment Email Error - {appointment_name}"
#         )


# # ---------------------------------- Appointment test View Dashboard -----------------------------------------
# @frappe.whitelist()
# def appointment_chart():
#     causes = [
#         "Fever", "Cough, cold", "Body aches", "Weakness, tiredness", "Minor infections",
#         "Diabetes", "Hypertension", "Thyroid issues", "Asthma/COPD", "Blood tests",
#         "X-ray, MRI, CT scan", "ECG, ECHO", "Anxiety", "Depression",
#         "Counseling or therapy sessions", "Pregnancy check-ups", "Irregular periods",
#         "Menopause-related symptoms", "Annual physicals", "Cancer screening",
#         "Blood pressure/diabetes screening", "Sprains", "Minor cuts", "Sudden fever",
#         "Others...",
#     ]

#     counts = [frappe.db.count("Appointment test", {"cause": cause}) for cause in causes]
#     return {"labels": causes, "values": counts}

































































# # Copyright (c) 2025, Sundar and contributors
# # For license information, please see license.txt
# import json
# import requests
# import frappe  
# from frappe import _
# from frappe.model.document import Document
# from frappe.model.naming import make_autoname
# from frappe.utils import validate_email_address


# class Appointmenttest (Document):
#     # --------------------------------- Auto Increment for Reg number -------------------------------
#     def autoname(self):
#         if not self.med_number:
#             self.med_number = make_autoname("MED-NC.####")
#             # self.name = self.med_number
            
#     # -------------------------------- Full name & basic validations --------------------------------
#     def before_save(self):
#         self.full_name = f"{self.first_name} {self.last_name or ''}".strip()

#         if self.available_doctors != 1:
#             frappe.throw(
#                 _("Please check the box to confirm doctor availability and share medical history.")
#             )

#         if self.email and not validate_email_address(self.email):
#             frappe.throw(_("Please enter a valid email address"))

#     # -------------------------------- Send email + create Consultation on submit -------------------
#     def on_submit(self):
#         if not self.email:
#             frappe.throw(_("No email found for appointment {0}").format(self.name))

#         # PDF of the appointment
#         pdf_data = frappe.get_print(
#             "Appointment test",
#             self.name,
#             print_format="Appointment Test",
#             as_pdf=True,
#         )
        
#         # Send email
#         frappe.sendmail(
#             recipients=[self.email],
#             subject=f"Appointment Confirmation - {self.name}",
#             message=frappe.render_template(
#                 "clinic_management/templates/email_template/email.html",
#                 {
#                     "full_name": self.full_name,
#                     "cause": self.cause,
#                     "select_appointment_day": self.select_appointment_day,
#                     "time_from": self.time_from,
#                     "time_to": self.time_to,
#                     "fix_your_time": self.fix_your_time,
#                 },
#             ),
#             attachments=[{"fname": f"Appointment-{self.name}.pdf", "fcontent": pdf_data}],
#             delayed=False, #for sending the eamil faster then the notification doctype
#         )

#         # Avoid duplicate Consultation for same appointment
#         existing = frappe.db.exists("Consultation", {"appointment": self.med_number})
#         if existing:
#             frappe.msgprint(
#                 msg=_("Consultation already exists: <b>{0}</b>").format(existing),
#                 title=_("Info"),
#                 indicator="green"
#             )
#             return existing

#         # Create Consultation
#         consult = frappe.new_doc("Consultation")
#         consult.appointment = self.name
#         consult.med_number = self.med_number
#         consult.patient_name = self.full_name
#         consult.patient_dob = self.date_of_birth
#         consult.gender = self.gender
#         consult.medical_condition = self.cause
#         consult.age = self.age
#         consult.doctor = self.drs_for_cause
#         consult.medical_history = self.medical_history
#         consult.email = self.email
#         consult.insert()
#         frappe.db.commit()
#         frappe.msgprint(
#             msg=_("✔ Your Appointment is Successfully Booked <b>{0}</b>. "
#                   "Consultation Created: <b>{1}</b>").format(self.full_name, consult.name),
#             title=_("Success"),
#             indicator="green",
#         )

#         return consult.name


# # ---------------------------------- Appointment test View Dashboard -----------------------------------------
# @frappe.whitelist()
# def appointment_chart():
#     causes = [
#         "Fever", "Cough, cold", "Body aches", "Weakness, tiredness", "Minor infections",
#         "Diabetes", "Hypertension", "Thyroid issues", "Asthma/COPD", "Blood tests",
#         "X-ray, MRI, CT scan", "ECG, ECHO", "Anxiety", "Depression",
#         "Counseling or therapy sessions", "Pregnancy check-ups", "Irregular periods",
#         "Menopause-related symptoms", "Annual physicals", "Cancer screening",
#         "Blood pressure/diabetes screening", "Sprains", "Minor cuts", "Sudden fever",
#         "Others...",
#     ]

#     counts = [frappe.db.count("Appointment test", {"cause": cause}) for cause in causes]
#     return {"labels": causes, "values": counts}

# ---------------------------------- Geolocation mapping to Address -----------------------------------------
# @frappe.whitelist()
# def fetch_address_from_location(select_your_location=None):
    # try:
    #     if not select_your_location:
    #         lat = 10.8505
    #         lon = 78.6938
    #     else:
    #         mapdata = json.loads(select_your_location or "{}").get("features", [None])[0]
    #         if not mapdata or mapdata.get("geometry", {}).get("type") != "Point":
    #             frappe.throw(_("Invalid location data."))

    #         lat = mapdata["geometry"]["coordinates"][1]
    #         lon = mapdata["geometry"]["coordinates"][0]

    #     url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}"
    #     headers = {"User-Agent": "FrappeApp"}
    #     response = requests.get(url, headers=headers, timeout=5)

    #     if response.status_code == 200:
    #         data = response.json()
    #         return data.get("display_name", "Unknown location")

    #     frappe.throw(_("Failed to fetch location data from OpenStreetMap."))
    # except Exception:
    #     frappe.log_error(frappe.get_traceback(), "Reverse Geocode Error")
    #     frappe.throw(_("Something went wrong while fetching the address. Please try again."))

        
#-------------------- Sending Email and Routing the appointment to Consultation --------------------
# def on_submit(doc, method):
#     if not doc.email:
#         frappe.throw(f"No email found for appointment {doc.name}")

#     pdf_data = frappe.get_print(
#         "Appointment test",
#         doc.name,
#         print_format="Appointment Test",
#         as_pdf=True
#     )

#     frappe.sendmail(
#         recipients=[doc.email],
#         subject=f"Appointment Confirmation - {doc.name}",
#         message=frappe.render_template(
#             "clinic_management/templates/email_template/email.html",
#             {
#                 "full_name": doc.full_name,
#                 "cause": doc.cause,
#                 "select_appointment_day": doc.select_appointment_day,
#                 "time_from": doc.time_from,
#                 "time_to": doc.time_to,
#                 "fix_your_time": doc.fix_your_time
#             }
#         ),
#         attachments=[{
#             "fname": f"Appointment-{doc.name}.pdf",
#             "fcontent": pdf_data
#         }],
#         delayed=False
#     )
#     create_consultation(patient_appointment=doc.name)

#     frappe.msgprint(
#         msg=f"✔ Your Appointment is Successfully Booked <b>{doc.full_name}</b>.",
#         title="Success",
#         indicator="green"
#     )

# -------------------------Fetching the data from one doctype to Consultation Doctype---------------------

        


