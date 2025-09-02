# Copyright (c) 2025, Sundar and contributors
# For license information, please see license.txt

import frappe
from frappe import _

def execute(filters=None):
    columns, data = get_columns(), get_values(filters or {})
    chart = get_chart(data)
    return columns, data, None, chart

def get_columns():
    return [
        {"fieldname": "med_number","label": _("Med Number"),"fieldtype": "Data","width": 200,},
        {"fieldname": "full_name","label": _("Full Name"),"fieldtype": "Data","width": 300,},
        {"fieldname": "mobile_number","label": _("Mobile Number"),"fieldtype": "Data","width": 200,},
        {"fieldname": "gender","label": _("Gender"),"fieldtype": "Data","width": 150,},
        {"fieldname": "drs_for_cause","label": _("Cause"),"fieldtype": "Data","width": 300,},
    ]

def get_values(filters):
    condition = "1=1"
    if filters.get("med_number"):
        condition += f" AND A.med_number LIKE '%{filters.get('med_number')}%'"
    if filters.get("full_name"):
        condition += f" AND A.full_name LIKE '%{filters.get('full_name')}%'"
    if filters.get("mobile_number"):
        condition += f" AND A.mobile_number LIKE '%{filters.get('mobile_number')}%'"
    if filters.get("gender"):
        condition += f" AND A.gender = '{filters.get('gender')}'"
    if filters.get("drs_for_cause"):
        condition += f" AND A.drs_for_cause LIKE '%{filters.get('drs_for_cause')}%'"

    query = f"""
        SELECT 
            A.med_number,
            A.full_name,
            A.mobile_number,
            A.gender,
            A.drs_for_cause
        FROM
            `tabAppointment test` A
        WHERE
            {condition}
        ORDER BY
            A.creation DESC
    """
    return frappe.db.sql(query, as_dict=True)

def get_chart(data):
    labels = []
    cause_count = {}

    for row in data:
        cause = row.get("drs_for_cause") or "Unknown"
        if cause not in cause_count:
            cause_count[cause] = 0
        cause_count[cause] += 1

    labels = list(cause_count.keys())
    values = list(cause_count.values())

    chart = {
        "data": {
            "labels": labels,
            "datasets": [
                {
                    "name": "Cause Count",
                    "values": values
                }
            ]
        },
        "type": "line",
        "height": 300,
        "colors": ['#1f77b4']
    }
    return chart

