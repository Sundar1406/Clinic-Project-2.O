# Copyright (c) 2025, Sundar and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import flt
from frappe.model.document import Document


class InvoiceBill(Document):
   def on_update(self):
    if not self.email:
        frappe.throw(f"No patient email found for Invoice Bill {self.name}")

    # ---------------- Generate PDF from the 'Invoice Bill' print format ----------------
    pdf_data = frappe.get_print(
        "Invoice Bill",
        self.name,
        print_format="Invoice Bill",
        as_pdf=True
    )

    # ---------------- Send email with PDF attachment ----------------
    frappe.sendmail(
        recipients=[self.email],
        subject=f"Invoice Confirmation - {self.name}",
        message=frappe.render_template(
            "clinic_management/templates/email_template/bill.html",
            {
                "name": self.name,
                "patient": self.patient,
                "med_number": self.med_number,
                "payment_status": self.payment_status,
                "payment_date": self.payment_date,
                "total_amount": self.total_amount,
                "payment_id": self.payment_id
            }
        ),
        attachments=[{
            "fname": f"Invoice-{self.name}.pdf",
            "fcontent": pdf_data
        }],
        delayed=False
    )

    
#----------------------------------------Amount Calculation------------------------------------------
def validate(self):
    self.total_amount = 0
    for item in self.items:
        item.amount = flt(item.quantity) * flt(item.rate_of_the_product)
        self.total_amount += item.amount

#--------------------------------Data transfer from Pharmacy to Invoice-------------------------------- 
@frappe.whitelist()
def create_pharmacy(ph_sale):
    item = frappe.get_doc("Pharmacy Sale", ph_sale)
    frappe.log_error("itemsss", item)

    consultation_fee = frappe.get_all(
        "Consultation",
        filters={"med_number": item.get('med_number')},
        fields="consultation_fee"
    )

    pharmacy_amount = item.get("total_amount")

    lab = frappe.get_all(
        "Lab Test",
        filters={"med_number": item.get('med_number')},
        fields="rate"
    )

    frappe.log_error("labbabb")
    frappe.log_error(
        title="item",
        message=consultation_fee[0].get("consultation_fee")
    )

    lab_rate = lab[0].get("rate") if lab else 0

    bill = frappe.new_doc("Invoice Bill")
    bill.med_number = item.get("med_number")
    bill.patient = item.get("name")
    bill.email = item.get("email")

    bill.append("items", {
        "consultation_fee": consultation_fee[0].get("consultation_fee") if consultation_fee and consultation_fee[0].get("consultation_fee") else 0,
        "pharmacy_bill": pharmacy_amount if pharmacy_amount else 0,
        "lab_test_fee": lab_rate
    })

    bill.total_amount = (
        (consultation_fee[0].get("consultation_fee") if consultation_fee and consultation_fee[0].get("consultation_fee") else 0)
        + (pharmacy_amount if pharmacy_amount else 0)
        + lab_rate
    )

    bill.insert(ignore_permissions=True)
    frappe.log_error("billll", bill.name)
    frappe.db.commit()

    frappe.log_error(title="test", message=bill)

    if bill.name:
        return bill.name


    

            
            

