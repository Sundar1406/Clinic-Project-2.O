// Copyright (c) 2025, Sundar and contributors
// For license information, please see license.txt

frappe.ui.form.on('Appointment test', {
    refresh(frm) {

        if (frm.doc.website){
            frm.add_web_link(frm.doc.website,'🩸 Go to Official Website')
        }
// --------------------------------Dr Selection and Slot Allocation----------------------------------

        if (!frm.is_new() && frm.doc.drs_for_cause) {
            load_doctor_days(frm);
        }
    },
    
    onload(frm) {
        load_doctor_days(frm);
    },

    drs_for_cause(frm) {
        load_doctor_days(frm);
    },

    select_appointment_day(frm) {
        handle_day_selection(frm);
    },

    before_save(frm) {
        load_doctor_days(frm);
    }
});


function load_doctor_days(frm) {
    if (!frm.doc.drs_for_cause) 
        return clear_fields(frm);

    frappe.db.get_doc('Doctor Info', frm.doc.drs_for_cause).then(doc => {
        const days = (doc.availability || []).map(r => r.day?.trim()).filter(Boolean);
        if (!days.length) 
            return no_availability(frm);

        frm.set_df_property('select_appointment_day', 'options', days.join('\n'));
        frm.refresh_field('select_appointment_day');

        if (frm.doc.select_appointment_day && days.includes(frm.doc.select_appointment_day)) {
            fetch_times_for_selected_day(frm, doc);
        } else {
            frm.set_value('select_appointment_day', '');
        }
    }).catch(show_doc_error);
}


function handle_day_selection(frm) {
    if (!frm.doc.drs_for_cause) {
        frappe.msgprint('Please select a doctor first.');
        frm.set_value('select_appointment_day', '');
        return;
    }
    if (!frm.doc.select_appointment_day) 
        return clear_fields(frm);

    frappe.db.get_doc('Doctor Info', frm.doc.drs_for_cause)
        .then(doc => fetch_times_for_selected_day(frm, doc))
        .catch(show_doc_error);
}


function fetch_times_for_selected_day(frm, doctor_doc) {
    const daySelected = frm.doc.select_appointment_day?.trim().toLowerCase();
    const match = (doctor_doc.availability || []).find(r => r.day?.trim().toLowerCase() === daySelected);

    if (!match) 
        return no_timeslot(frm, daySelected);

    const startMin = parseTimeToMinutes(match.time_from);
    const endMin = parseTimeToMinutes(match.time_to);

    if (startMin === null || endMin === null || endMin <= startMin) {
        set_fix_time_options(frm, []);
        return frappe.msgprint(__('Invalid or unsupported time format.'));
    }

    frm.set_value('time_from', match.time_from);
    frm.set_value('time_to', match.time_to);

    const allSlots = getFiveEqualTimeSlots(startMin, endMin);

    frappe.db.get_list("Appointment test", {
        fields: ["fix_your_time"],
        filters: {
            drs_for_cause: frm.doc.drs_for_cause,
            select_appointment_day: frm.doc.select_appointment_day,
            name: ["!=", frm.doc.name]
        },
        limit: 1000
    }).then(records => {
        const bookedSlots = records.map(r => r.fix_your_time).filter(Boolean);
        const availableSlots = allSlots.filter(slot => !bookedSlots.includes(slot));
        set_fix_time_options(frm, availableSlots);
    });
}


function set_fix_time_options(frm, slots) {
    frm.set_df_property('fix_your_time', 'options', slots.length ? slots.join('\n') : '');
    frm.refresh_field('fix_your_time');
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
    if (m) { ampm = m[0].toLowerCase().replace(/\./g, ''); s = s.replace(m[0], '').trim(); }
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


const clear_fields = frm => {
    frm.set_df_property('select_appointment_day', 'options', '');
    ['select_appointment_day', 'time_from', 'time_to'].forEach(f => frm.set_value(f, ''));
    set_fix_time_options(frm, []);
};
const no_availability = frm => { clear_fields(frm); frappe.msgprint('No availability defined for this doctor.'); };
const no_timeslot = (frm, day) => { clear_fields(frm); frappe.msgprint(`No time slot found for ${day}.`); };
const show_doc_error = err => { console.error(err); frappe.msgprint('Could not load Doctor Info.'); };
