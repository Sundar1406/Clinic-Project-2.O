# Copyright (c) 2025, Sundar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class DoctorInfo(Document):
    pass
# @frappe.whitelist()
# def get_doctor_shift_counts():
#     day_count = frappe.db.count('Doctor Info', {
#         'shift_timing': 'Day'
#         })
#     print('-------------', day_count)
#     night_count = frappe.db.count('Doctor Info', {
#         'shift_timing': 'Night'
#         })
#     print('-----------', night_count)
    
#     total_dr = frappe.db.count('Doctor Info')
    
#     return {
#         'day_count': day_count,
#         'night_count': night_count,
#         'total_dr': total_dr
#         }
