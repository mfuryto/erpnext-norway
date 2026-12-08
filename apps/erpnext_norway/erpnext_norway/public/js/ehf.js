frappe.ui.form.on('Sales Invoice', {
    refresh(frm) {
        if (frm.doc.docstatus === 1 && frm.doc.custom_norway_invoice_delivery === 'EHF'
                && frm.doc.custom_norway_ehf_xml) {
            frm.add_custom_button('Send EHF via Recommand', () => {
                frm.call({method: 'erpnext_norway.recommand.send', args: {name: frm.doc.name},
                    freeze: true, callback: r => frappe.msgprint(r.message.message)});
            });
            frm.add_custom_button('Hent EHF-leveringsstatus', () => {
                frm.call({method: 'erpnext_norway.recommand.status', args: {name: frm.doc.name},
                    freeze: true, callback: r => frappe.msgprint(r.message.message)});
            });
            frm.dashboard.set_headline_alert(__('EHF-fil er klargjort. Hent leveringsstatus for resultatet av en sending.'), 'blue');
        }
    }
});
