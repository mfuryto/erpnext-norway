// Use the native invoice fields and private Attach download, without a new workspace.
const {chromium}=require('playwright');const assert=require('node:assert/strict');
(async()=>{
 const base=process.env.ERP_LANGUAGE_TEST_URL;assert.match(base||'',/^http:\/\/127\.0\.0\.1:\d+$/);
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const context=await browser.newContext({baseURL:base,viewport:{width:1440,height:1080}});
  assert.equal((await context.request.post('/api/method/login',{form:{usr:'runtime-ehf@example.invalid',pwd:'Synthetic-ehf-owner-only-2026!'}})).status(),200);
  const response=await context.request.get('/api/resource/Sales%20Invoice?filters='+encodeURIComponent(JSON.stringify({company:'Runtime EHF Example',docstatus:1,custom_norway_invoice_delivery:'EHF'})));
  assert.equal(response.status(),200);const name=(await response.json()).data[0].name;
  const page=await context.newPage();page.setDefaultTimeout(60000);const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('/desk/sales-invoice/'+encodeURIComponent(name));
  await page.waitForFunction(()=>window.cur_frm?.doctype==='Sales Invoice'&&cur_frm.doc.custom_norway_ehf_xml&&!frappe.request.ajax_count);
  const fields=await page.evaluate(()=>({system:frappe.user_roles.includes('System Manager'),
   channel:__(cur_frm.fields_dict.custom_norway_invoice_delivery.df.label),reference:__(cur_frm.fields_dict.custom_norway_ehf_buyer_reference.df.label),
   xml:__(cur_frm.fields_dict.custom_norway_ehf_xml.df.label),readonly:cur_frm.fields_dict.custom_norway_ehf_xml.df.read_only,
   url:cur_frm.doc.custom_norway_ehf_xml}));
  assert.equal(fields.system,false);assert.equal(fields.channel,'Leveringsmåte for faktura');assert.equal(fields.reference,'EHF-mottakerreferanse');
  assert.equal(fields.xml,'EHF-fil');assert.equal(fields.readonly,1);
  await page.getByText(/^EHF-fil er klargjort\./).waitFor();
  await page.getByRole('button',{name:'Send EHF via Recommand',exact:true}).waitFor();
  await page.getByRole('button',{name:'Hent EHF-leveringsstatus',exact:true}).waitFor();
  const xml=await context.request.get(fields.url);assert.equal(xml.status(),200);assert.match(await xml.text(),/<(?:Invoice|CreditNote)\b/);
  const originalTaxId=await page.evaluate(()=>cur_frm.doc.tax_id);
  assert.equal(originalTaxId,'999999980');
  const drafts=await context.request.get('/api/resource/Sales%20Invoice?filters='+encodeURIComponent(JSON.stringify({
   company:'Runtime EHF Example',docstatus:0,custom_norway_ehf_buyer_reference:'Customer tax ID refresh browser'})));
  assert.equal(drafts.status(),200);const draft=(await drafts.json()).data[0].name;
  const source=await context.request.get('/api/resource/Sales%20Invoice/'+encodeURIComponent(draft));
  assert.equal(source.status(),200);assert.equal((await source.json()).data.tax_id,'999999980');
  await page.goto('/desk/sales-invoice/'+encodeURIComponent(draft));
  await page.waitForFunction(name=>window.cur_frm?.doc?.name===name&&cur_frm.doc.tax_id==='999999999'&&!frappe.request.ajax_count,draft);
  assert.equal(await page.evaluate(()=>cur_frm.is_dirty()),true);
  assert.equal(await page.evaluate(()=>cur_frm.fields_dict.tax_id.df.read_only),1);
  await page.evaluate(()=>cur_frm.save());
  const saved=await context.request.get('/api/resource/Sales%20Invoice/'+encodeURIComponent(draft));
  assert.equal(saved.status(),200);const updated=(await saved.json()).data;
  assert.equal(updated.tax_id,'999999999');assert.equal(updated.name,draft);assert.equal(updated.docstatus,0);
  await page.goto('/desk/sales-invoice/'+encodeURIComponent(name));
  await page.waitForFunction(name=>window.cur_frm?.doc?.name===name&&!frappe.request.ajax_count,name);
  assert.equal(await page.evaluate(()=>cur_frm.doc.tax_id),originalTaxId);
  const preserved=await context.request.get(fields.url);
  assert.equal(preserved.status(),200);assert.equal(await preserved.text(),await xml.text());
  // The ordinary Customer form reuses EDocument's two native Custom Fields.
  const customers=await context.request.get('/api/resource/Customer?filters='+encodeURIComponent(JSON.stringify({customer_name:'Synthetic foreign EHF Sweden'})));
  assert.equal(customers.status(),200);const customer=(await customers.json()).data[0].name;
  await page.goto('/desk/customer/'+encodeURIComponent(customer));
  await page.waitForFunction(name=>window.cur_frm?.doctype==='Customer'&&cur_frm.doc.name===name&&!frappe.request.ajax_count,customer);
  const address=await page.evaluate(()=>({scheme:__(cur_frm.fields_dict.edocument_electronic_address_scheme.df.label),
   address:__(cur_frm.fields_dict.edocument_electronic_address.df.label),
   type:cur_frm.fields_dict.edocument_electronic_address_scheme.df.options,
   filters:JSON.parse(cur_frm.fields_dict.edocument_electronic_address_scheme.df.link_filters),
   value:cur_frm.doc.edocument_electronic_address}));
  assert.equal(address.scheme,'Elektronisk adresseskjema');assert.equal(address.address,'Elektronisk adresse');
  assert.equal(address.type,'Common Code');assert.equal(address.value,'9999999999');
  assert.deepEqual(address.filters,[['Common Code','code_list','=','urn:peppol:id:codelist:eas']]);
  const search=await page.evaluate(async()=> (await frappe.call({method:'frappe.desk.search.search_link',args:{doctype:'Common Code',txt:'0184',
   filters:{code_list:'urn:peppol:id:codelist:eas'}}})).message);
  assert.ok(search.length);
  const guest=await browser.newContext({baseURL:base});assert.equal((await guest.request.get(fields.url)).status(),403);await guest.close();
  assert.deepEqual(errors,[]);await page.screenshot({path:'/tmp/erpnext-ehf-nb.png',fullPage:true});
  console.log('PASS native draft tax ID refresh, submitted XML retained; NB EHF fields and foreign recipient scheme/address with native filtered code lookup under ordinary roles; private download and guest403');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1);});
