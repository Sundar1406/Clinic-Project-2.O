// Copyright (c) 2025, Sundar and contributors
// For license information, please see license.txt

frappe.ready(function() {
    load_doctor_days();

    frappe.web_form.on('drs_for_cause', function(field, value) {
        load_doctor_days();
    });

    frappe.web_form.on('select_appointment_day', function(field, value) {
        handle_day_selection();
    });
});


function load_doctor_days() {
    const doctor = frappe.web_form.get_value('drs_for_cause');
    
    if (!doctor) {
        return clear_fields();
    }

    frappe.call({
        method: 'frappe.client.get',
        args: {
            doctype: 'Doctor Info',
            name: doctor
        },
        callback: function(r) {
            if (r.message) {
                const doc = r.message;
                const days = (doc.availability || [])
                    .map(row => row.day?.trim())
                    .filter(Boolean);
                
                if (!days.length) {
                    return no_availability();
                }

                // Set day options
                set_day_options(days);

                const selectedDay = frappe.web_form.get_value('select_appointment_day');
                if (selectedDay && days.includes(selectedDay)) {
                    fetch_times_for_selected_day(doc);
                } else {
                    frappe.web_form.set_value('select_appointment_day', '');
                }
            }
        },
        error: function(err) {
            show_doc_error(err);
        }
    });
}


function handle_day_selection() {
    const doctor = frappe.web_form.get_value('drs_for_cause');
    
    if (!doctor) {
        // frappe.msgprint('Please select a doctor first.');
        frappe.web_form.set_value('select_appointment_day', '');
        return;
    }

    const selectedDay = frappe.web_form.get_value('select_appointment_day');
    if (!selectedDay) {
        return clear_fields();
    }

    frappe.call({
        method: 'frappe.client.get',
        args: {
            doctype: 'Doctor Info',
            name: doctor
        },
        callback: function(r) {
            if (r.message) {
                fetch_times_for_selected_day(r.message);
            }
        },
        error: function(err) {
            show_doc_error(err);
        }
    });
}


function fetch_times_for_selected_day(doctor_doc) {
    const daySelected = frappe.web_form.get_value('select_appointment_day')?.trim().toLowerCase();
    const match = (doctor_doc.availability || [])
        .find(r => r.day?.trim().toLowerCase() === daySelected);

    if (!match) {
        return no_timeslot(daySelected);
    }

    const startMin = parseTimeToMinutes(match.time_from);
    const endMin = parseTimeToMinutes(match.time_to);

    if (startMin === null || endMin === null || endMin <= startMin) {
        set_fix_time_options([]);
        return frappe.msgprint(__('Invalid or unsupported time format.'));
    }

    frappe.web_form.set_value('time_from', match.time_from);
    frappe.web_form.set_value('time_to', match.time_to);

    const allSlots = getFiveEqualTimeSlots(startMin, endMin);
    const doctor = frappe.web_form.get_value('drs_for_cause');
    const selectedDay = frappe.web_form.get_value('select_appointment_day');

    // Fetch booked appointments
    frappe.call({
        method: 'frappe.client.get_list',
        args: {
            doctype: 'Appointment test',
            fields: ['fix_your_time'],
            filters: {
                drs_for_cause: doctor,
                select_appointment_day: selectedDay
            },
            limit_page_length: 1000
        },
        callback: function(r) {
            const bookedSlots = (r.message || [])
                .map(row => row.fix_your_time)
                .filter(Boolean);
            
            const availableSlots = allSlots.filter(slot => !bookedSlots.includes(slot));
            set_fix_time_options(availableSlots);
        }
    });
}


function set_day_options(days) {
    const field = frappe.web_form.get_field('select_appointment_day');
    if (field && field.df) {
        field.df.options = days.join('\n');
        field.refresh();
    }
}


function set_fix_time_options(slots) {
    const field = frappe.web_form.get_field('fix_your_time');
    if (field && field.df) {
        field.df.options = slots.length ? slots.join('\n') : '';
        field.refresh();
    }
}


function getFiveEqualTimeSlots(startMin, endMin) {
    const interval = (endMin - startMin) / 20;
    return Array.from({ length: 20 }, (_, i) => {
        const s = Math.round(startMin + i * interval);
        const e = (i === 19) ? endMin : Math.round(startMin + (i + 1) * interval);
        return `${to12Hour(s)} - ${to12Hour(Math.max(e, s + 1))}`;
    });
}


function parseTimeToMinutes(timeStr) {
    if (!timeStr) 
        return null;
    
    let s = timeStr.trim(), ampm = null;
    const m = s.match(/([ap]\.?m\.?|am|pm)$/i);
    
    if (m) { 
        ampm = m[0].toLowerCase().replace(/\./g, ''); 
        s = s.replace(m[0], '').trim(); 
    }
    
    const [hhRaw, mmRaw = '0'] = s.split(':');
    let hh = parseInt(hhRaw, 10), mm = parseInt(mmRaw, 10);
    
    if (isNaN(hh) || isNaN(mm) || hh > 23 || mm > 59) 
        return null;
    
    if (ampm) {
        const isPM = ampm.startsWith('p');
        if (isPM && hh < 12) hh += 12;
        if (!isPM && hh === 12) hh = 0;
    }
    
    return hh * 60 + mm;
}


function to12Hour(mins) {
    let h = Math.floor(mins / 60), m = mins % 60;
    const ampm = h >= 12 ? 'PM' : 'AM';
    h = h % 12 || 12;
    return `${h}:${String(m).padStart(2, '0')} ${ampm}`;
}


function clear_fields() {
    set_day_options([]);
    frappe.web_form.set_value('select_appointment_day', '');
    frappe.web_form.set_value('time_from', '');
    frappe.web_form.set_value('time_to', '');
    set_fix_time_options([]);
}


function no_availability() {
    clear_fields();
    frappe.msgprint('No availability defined for this doctor.');
}


function no_timeslot(day) {
    clear_fields();
    frappe.msgprint(`No time slot found for ${day}.`);
}


function show_doc_error(err) {
    console.error(err);
    frappe.msgprint('Could not load Doctor Info.');
}