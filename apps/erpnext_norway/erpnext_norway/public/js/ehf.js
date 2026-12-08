// Core fetch_from refreshes tax_id on save. Also show the current value when a
// draft is reopened; never copy master-data changes into a submitted invoice.
async function norway_refresh_customer_tax_id(frm) {
    const doc = frm.doc;
    if (doc.docstatus !== 0 || !doc.customer) return;
    const customer = doc.customer;
    const request = (frm.__norway_customer_tax_id_request || 0) + 1;
    frm.__norway_customer_tax_id_request = request;
    const { message } = await frappe.db.get_value('Customer', customer, 'tax_id');
    if (frm.doc !== doc || doc.docstatus !== 0 || doc.customer !== customer ||
            frm.__norway_customer_tax_id_request !== request ||
            !message || !Object.hasOwn(message, 'tax_id')) return;
    if ((doc.tax_id || '') !== (message.tax_id || '')) {
        await frm.set_value('tax_id', message.tax_id || '');
    }
}

frappe.ui.form.on('Sales Invoice', {
    customer: norway_refresh_customer_tax_id,
    refresh(frm) {
        if (frm.doc.docstatus === 0) return norway_refresh_customer_tax_id(frm);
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
