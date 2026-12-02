import type {Schemas} from "./client.js";

export interface ConsentActions {
 review():Promise<Schemas["ConsentReview"]>;
 request(deselected:string[]):Promise<Schemas["CaseStatus"]>;
 approve(code:string):Promise<Schemas["CaseStatus"]>;
 resend(idem:string):Promise<Schemas["CaseStatus"]>;
 fallback(contactRef:string,idem:string):Promise<Schemas["CaseStatus"]>;
 decline():Promise<Schemas["CaseStatus"]>;
 selectContact?(contactRef:string):Promise<Schemas["CaseStatus"]>;
 resolveContact?(kind:"PHONE"|"EMAIL",value:string):Promise<string>;
}
export interface SendAttempt {kind:"resend"|"fallback";idem:string;contactRef?:string;}
export interface ConsentOptions {
 initialSendAttempt?:SendAttempt;
 providerSelection?:{
  options(country?:string):Promise<Schemas["ProviderChoices"]>;
  select(country:string,brandId:string|null):Promise<unknown>;
  countries:ReadonlyArray<{code:string;label:string}>;
 };
 persistSendAttempt?:(attempt:SendAttempt|null)=>Promise<void>;
 actions:ConsentActions;
 offeringLabels?:Readonly<Record<string,string>>;
 contacts?:ReadonlyArray<{reference:string;label:string}>;
 onApproved?:()=>void;
}
const messages={
 en:{
  provider:"Choose your provider",country:"Country",available:"Available",notYet:"Not yet available",unlisted:"My provider isn’t listed",next:"Continue",noService:"This provider cannot run this check. No message was sent and there is no charge.",
  authority:"Organisational authorization",authorityHelp:"Choose the checks to submit for review by your organisation.",submitReview:"Request review",awaitingReview:"Waiting for the requester and two designated approvers in the organisation console.",authorized:"Your organisation authorized the selected checks.",
  title:"Review your consent",loading:"Loading consent…",choose:"Choose the checks and the contact registered with this provider. Read the provider's notice before approving.",
  checks:"Requested checks",optional:"Optional",required:"Required",contact:"Contact registered with the provider",current:"Use current contact",different:"Use another contact",
  kind:"Contact type",phone:"Phone",email:"Email",value:"Registered contact",send:"Send code",notice:"Provider's consent notice",
  code:"Six-digit code",read:"I have read the notice and agree to the selected checks.",approve:"Approve selected checks",resend:"Send a new code",
  fallback:"No text? Use email",fallbackWait:"Email fallback available in {seconds} seconds.",fallbackEmail:"Email registered with the provider",
  fallbackSend:"Send email code",decline:"Decline",confirm:"Withdraw this unused consent?",confirmYes:"Confirm withdrawal",cancel:"Keep reviewing",
  approved:"Consent approved. You can continue.",declined:"Consent withdrawn. Unused consent can no longer be used.",expired:"This consent has expired. Return to the application to start again.",
  unavailable:"Consent is unavailable. Return to the application.",pending:"A code was requested. Enter it here; never share it with an agent.",
  failed:"The request could not be completed. Check the displayed status before trying again.",sends:"Sends remaining: {count}.",
  resendWait:"You can request another code in {seconds} seconds.",
  codeWrong:"That code was not accepted. Check the latest message and try again.",requester:"The requester needs to resolve this request before you can continue.",uncertain:"The outcome could not be confirmed. Refresh the status or retry the same send request.",
  locked:"The send limit has been reached.",refresh:"Refresh status",contactFailed:"The application could not resolve that contact."
 },
 fr:{
  provider:"Choisissez votre opérateur",country:"Pays",available:"Disponible",notYet:"Pas encore disponible",unlisted:"Mon opérateur ne figure pas dans la liste",next:"Continuer",noService:"Cet opérateur ne peut pas effectuer la vérification. Aucun message envoyé et aucuns frais.",
  authority:"Autorisation de l’organisation",authorityHelp:"Choisissez les vérifications à soumettre à votre organisation.",submitReview:"Demander un examen",awaitingReview:"En attente du demandeur et de deux approbateurs désignés dans la console de l’organisation.",authorized:"Votre organisation a autorisé les vérifications sélectionnées.",
  title:"Vérifiez votre consentement",loading:"Chargement du consentement…",choose:"Choisissez les vérifications et le contact enregistré auprès de ce fournisseur. Lisez la notice avant d’approuver.",
  checks:"Vérifications demandées",optional:"Facultatif",required:"Obligatoire",contact:"Contact enregistré auprès du fournisseur",current:"Utiliser le contact actuel",different:"Utiliser un autre contact",
  kind:"Type de contact",phone:"Téléphone",email:"E-mail",value:"Contact enregistré",send:"Envoyer le code",notice:"Notice de consentement du fournisseur",
  code:"Code à six chiffres",read:"J’ai lu la notice et j’accepte les vérifications sélectionnées.",approve:"Approuver les vérifications",resend:"Envoyer un nouveau code",
  fallback:"Pas de SMS ? Utilisez l’e-mail",fallbackWait:"L’envoi par e-mail sera disponible dans {seconds} secondes.",fallbackEmail:"E-mail enregistré auprès du fournisseur",
  fallbackSend:"Envoyer le code par e-mail",decline:"Refuser",confirm:"Retirer ce consentement inutilisé ?",confirmYes:"Confirmer le retrait",cancel:"Continuer la lecture",
  approved:"Consentement approuvé. Vous pouvez continuer.",declined:"Consentement retiré. Le consentement inutilisé ne peut plus être utilisé.",expired:"Ce consentement a expiré. Revenez à l’application pour recommencer.",
  unavailable:"Consentement indisponible. Revenez à l’application.",pending:"Un code a été demandé. Saisissez-le ici ; ne le partagez jamais avec un agent.",
  failed:"La demande n’a pas abouti. Vérifiez le statut affiché avant de réessayer.",sends:"Envois restants : {count}.",
  resendWait:"Vous pourrez demander un autre code dans {seconds} secondes.",
  codeWrong:"Ce code n’a pas été accepté. Vérifiez le dernier message et réessayez.",requester:"Le demandeur doit résoudre ce problème avant que vous puissiez continuer.",uncertain:"Le résultat n’a pas pu être confirmé. Actualisez le statut ou réessayez le même envoi.",
  locked:"La limite d’envois est atteinte.",refresh:"Actualiser le statut",contactFailed:"L’application n’a pas pu retrouver ce contact."
 }
} as const;
type Key=keyof typeof messages.en;
export function mountConsent(container:HTMLElement,options:ConsentOptions):{refresh:()=>Promise<void>;destroy:()=>void}{
 const root=document.createElement("section");root.className="oc-consent";root.setAttribute("aria-label",messages.en.title);container.append(root);
 let state:Schemas["ConsentReview"]|undefined,busy=false,dead=false,approved=false,version=0,fingerprint="";
 let pendingSend=options.initialSendAttempt;
 let locale:"en"|"fr"="en";
 const text=(key:Key)=>messages[locale][key];
 const node=<K extends keyof HTMLElementTagNameMap>(tag:K,value?:string):HTMLElementTagNameMap[K]=>{const n=document.createElement(tag);if(value!==undefined)n.textContent=value;return n;};
 const error=node("p");error.className="oc-consent-error";error.setAttribute("role","alert");
 const status=node("p",text("loading"));status.setAttribute("role","status");
 let wait:HTMLElement|undefined,resendWait:HTMLElement|undefined,fallback:HTMLFormElement|undefined;
 async function sendAgain(kind:"resend"|"fallback",contactRef?:string){
  if(pendingSend&&(pendingSend.kind!==kind||(contactRef!==undefined&&contactRef!==pendingSend.contactRef)))throw new Error("SEND_PENDING");
  if(!pendingSend){
   const attempt:SendAttempt={kind,idem:crypto.randomUUID(),...(contactRef?{contactRef}:{})};
   await options.persistSendAttempt?.(attempt);pendingSend=attempt;
  }
  if(pendingSend.kind==="resend")await options.actions.resend(pendingSend.idem);
  else await options.actions.fallback(pendingSend.contactRef!,pendingSend.idem);
  await options.persistSendAttempt?.(null);pendingSend=undefined;
 }
 function availability(){
  if(!state)return;
  const at=state.delivery?.email_fallback_at,remaining=at===undefined?0:Math.max(0,Math.ceil(at-Date.now()/1000));
  if(wait){wait.hidden=!at||remaining===0;wait.textContent=text("fallbackWait").replace("{seconds}",String(remaining));}
  const resendSeconds=Math.max(0,Math.ceil((state.delivery?.resend_at??0)-Date.now()/1000));
  if(resendWait){resendWait.hidden=!resendSeconds||Boolean(pendingSend);resendWait.textContent=text("resendWait").replace("{seconds}",String(resendSeconds));}
  if(fallback)fallback.hidden=!at||remaining>0||(!state.delivery?.sends_remaining&&pendingSend?.kind!=="fallback");
  if(fallback){
   const input=fallback.querySelector("input");
   if(input){input.required=pendingSend?.kind!=="fallback";input.dataset.locked=String(pendingSend?.kind==="fallback");}
  }
  for(const control of root.querySelectorAll<HTMLInputElement|HTMLButtonElement|HTMLSelectElement>("input,button,select")){
   if(control.dataset.sendKind==="resend")control.dataset.locked=String((!state.delivery?.sends_remaining||resendSeconds>0)&&pendingSend?.kind!=="resend");
   control.disabled=busy||control.dataset.locked==="true"||Boolean(pendingSend&&(control.dataset.needsStableSend==="true"||(control.dataset.sendKind&&control.dataset.sendKind!==pendingSend.kind)));
  }
 }
 const button=(label:Key,action:()=>Promise<unknown>)=>{const b=node("button",text(label));b.type="button";b.onclick=()=>void act(action);return b;};
 const field=(parent:HTMLElement,label:Key,type="text")=>{
  const wrap=node("label",text(label)),input=node("input");input.type=type;input.maxLength=254;wrap.append(input);parent.append(wrap);return input;
 };
 async function act(action:()=>Promise<unknown>){
  if(busy||dead)return;busy=true;error.textContent="";availability();
  try{await action();}catch(cause){
   const failure=cause as {code?:string;message?:string},code=failure?.code??failure?.message;
   const key:Key=code==="CONSENT_CODE_INVALID"?"codeWrong":code==="CONSENT_SEND_LIMIT"||code==="CONSENT_LOCKED"?"locked":
    ["INSUFFICIENT_FUNDS","SPEND_CAP_REACHED","CONSENT_SESSION_CAP_REACHED"].includes(code??"")?"requester":
    ["CLIENT_TRANSPORT_ERROR","CLIENT_PROTOCOL_ERROR","UPSTREAM_UNAVAILABLE","UPSTREAM_INVALID"].includes(code??"")?"uncertain":"failed";
   error.textContent=text(key);
  }
  finally{try{await refresh();}catch{error.textContent=text("failed");}busy=false;availability();}
 }
 function render(value:Schemas["ConsentReview"]){
  locale=value.locale?.startsWith("fr")?"fr":"en";root.lang=locale;const heading=text(value.lawful_basis?"authority":"title");root.setAttribute("aria-label",heading);
  root.replaceChildren(node("h2",heading),status,error);wait=undefined;resendWait=undefined;fallback=undefined;
  const terminal:Record<string,Key>={AWAITING_APPROVERS:"awaitingReview",APPROVED:value.lawful_basis?"authorized":"approved",DECLINED:"declined",EXPIRED:"expired",LOCKED:"expired"};
  if(value.status!=="OPEN"&&value.status!=="PENDING"){
   status.textContent=text(terminal[value.status]??"unavailable");
   if(value.status==="AWAITING_APPROVERS")root.append(button("refresh",refresh));
   if(value.status==="APPROVED"&&!approved){approved=true;options.onApproved?.();}
   return;
  }
  status.textContent=text(value.lawful_basis?"authorityHelp":value.status==="OPEN"?"choose":"pending");
  const contactSummary=node("p",text("contact")+": "+value.contact_hint);if(!value.lawful_basis)root.append(contactSummary);
  const form=node("form"),choices=node("fieldset");choices.append(node("legend",text("checks")));
  const boxes=new Map<string,HTMLInputElement>();
  for(const id of new Set([...value.selected,...value.optional])){
   const optional=value.optional.includes(id),wrap=node("label"),box=node("input");
   box.type="checkbox";box.checked=value.selected.includes(id);box.dataset.locked=String(!optional||value.status!=="OPEN");
   wrap.append(box,node("span",(options.offeringLabels?.[id]??id)+" · "+text(optional?"optional":"required")));choices.append(wrap);boxes.set(id,box);
  }
  form.append(choices);
  if(value.lawful_basis){
   form.append(button("submitReview",()=>options.actions.request([...boxes].filter(([id,b])=>value.optional.includes(id)&&!b.checked).map(([id])=>id))));root.append(form);availability();return;
  }
  if(value.status==="OPEN"){
   const saved=new Map<string,string>();const choose=node("select"),wrap=node("label",text("contact"));choose.setAttribute("aria-label",text("contact"));const current=node("option",text("current"));current.value="";choose.append(current);
   if(options.actions.selectContact)for(const contact of options.contacts??[]){const option=node("option",contact.label);option.value="saved_"+saved.size;saved.set(option.value,contact.reference);choose.append(option);}
   if(options.actions.selectContact&&options.actions.resolveContact){const option=node("option",text("different"));option.value="__custom";choose.append(option);}
   wrap.append(choose);form.append(wrap);
   const custom=node("fieldset");custom.hidden=true;custom.append(node("legend",text("different")));
   const kind=node("select"),kindLabel=node("label",text("kind"));for(const key of ["PHONE","EMAIL"] as const){const option=node("option",text(key==="PHONE"?"phone":"email"));option.value=key;kind.append(option);}
   kind.value=value.contact_kind;kind.setAttribute("aria-label",text("kind"));kindLabel.append(kind);custom.append(kindLabel);const contact=field(custom,"value");form.append(custom);
   choose.onchange=()=>{custom.hidden=choose.value!=="__custom";contact.required=!custom.hidden;};
   const send=node("button",text("send"));send.type="submit";form.append(send);
   form.onsubmit=e=>{e.preventDefault();void act(async()=>{
    let ref=choose.value;
    if(ref==="__custom"){
     const supplied=contact.value;contact.value="";
     ref=await options.actions.resolveContact!(kind.value as "PHONE"|"EMAIL",supplied);
     if(!ref)throw new Error("CONTACT_UNRESOLVED");
    }else{ref=saved.get(ref)??"";}
    if(ref)await options.actions.selectContact!(ref);
    await options.actions.request([...boxes].filter(([id,b])=>value.optional.includes(id)&&!b.checked).map(([id])=>id));
   });};
   root.append(form);
  }else{
   root.append(form);
   if(!value.notice){status.textContent=text("unavailable");return;}
   const notice=node("pre",value.notice);notice.className="oc-consent-notice";root.append(node("h3",text("notice")),notice);
   const approval=node("form"),code=field(approval,"code");code.required=true;code.maxLength=6;code.minLength=6;code.pattern="[0-9]{6}";code.inputMode="numeric";code.autocomplete="one-time-code";
   const agreement=node("label"),check=node("input");check.type="checkbox";check.required=true;agreement.append(check,node("span",text("read")));approval.append(agreement);
   const submit=node("button",text("approve"));submit.type="submit";submit.dataset.needsStableSend="true";approval.append(submit);
   approval.onsubmit=e=>{e.preventDefault();if(pendingSend)return;const supplied=code.value;code.value="";void act(()=>options.actions.approve(supplied));};
   const resend=button("resend",()=>{code.value="";return sendAgain("resend");});
   resend.dataset.sendKind="resend";
   resend.dataset.locked=String(!value.delivery?.sends_remaining);
   resendWait=node("p");
   root.append(approval,resendWait,node("p",text("sends").replace("{count}",String(value.delivery?.sends_remaining??0))),resend);
   if(value.contact_kind==="PHONE"&&options.actions.resolveContact){
    wait=node("p");root.append(wait);fallback=node("form");fallback.append(node("h3",text("fallback")));
    const email=field(fallback,"fallbackEmail","email");email.required=true;email.autocomplete="email";
    const send=node("button",text("fallbackSend"));send.type="submit";send.dataset.sendKind="fallback";fallback.append(send);
    fallback.onsubmit=e=>{e.preventDefault();const supplied=email.value;email.value="";code.value="";void act(async()=>{
     const ref=pendingSend?.kind==="fallback"?pendingSend.contactRef!:await options.actions.resolveContact!("EMAIL",supplied);
     if(!ref)throw new Error("CONTACT_UNRESOLVED");
     await sendAgain("fallback",ref);
    });};
    root.append(fallback);
   }
  }
  const confirm=node("div");confirm.hidden=true;confirm.append(node("p",text("confirm")),button("confirmYes",()=>options.actions.decline()));
  const cancel=node("button",text("cancel"));cancel.type="button";cancel.onclick=()=>{confirm.hidden=true;};confirm.append(cancel);
  const decline=node("button",text("decline"));decline.type="button";decline.onclick=()=>{confirm.hidden=false;};
  root.append(decline,confirm,button("refresh",()=>refresh()));availability();
 }
 let choosing=Boolean(options.providerSelection);
 async function showProviders(code?:string){
  const actions=options.providerSelection;
  if(!actions)return;
  const seq=++version;
  const v=await actions.options(code);
  if(dead||seq!==version)return;
  if(v.status==="OPEN"){choosing=false;await refresh();return;}
  locale=v.locale?.startsWith("fr")?"fr":"en";
  root.replaceChildren(node("h2",text("provider")),error,status);
  if(v.status!=="AWAITING_PROVIDER"){status.textContent=text("noService");return;}
  status.textContent="";
  const label=node("label",text("country")),countries=node("select");countries.setAttribute("aria-label",text("country"));countries.append(new Option("—",""));
  for(const c of actions.countries)countries.add(new Option(c.label,c.code));
  countries.value=v.country??"";label.append(countries);root.append(label);
  const form=node("form"),fieldset=node("fieldset");fieldset.append(node("legend",text("provider")));
  countries.onchange=()=>{form.remove();if(countries.value)void showProviders(countries.value).catch(()=>{error.textContent=text("failed");});};
  if(!v.providers||!v.country)return;
  const radio=(id:string,name:string)=>{const wrap=node("label",name),r=node("input");r.type="radio";r.name="provider";r.value=id;r.required=true;wrap.prepend(r);fieldset.append(wrap);};
  for(const [key,heading] of [["available","available"],["not_yet_available","notYet"]] as const){
   if(v.providers[key].length){fieldset.append(node("h3",text(heading)));for(const brand of v.providers[key])radio(brand.id,brand.name);}
  }
  radio("",text("unlisted"));const next=node("button",text("next"));next.type="submit";form.append(fieldset,next);root.append(form);
  form.onsubmit=async e=>{e.preventDefault();if(busy)return;const value=new FormData(form).get("provider");if(typeof value!=="string"||!v.country)return;
   busy=true;next.disabled=true;countries.disabled=true;
   try{await actions.select(v.country,value||null);choosing=false;await refresh();}
   catch{try{await showProviders(v.country);}catch{error.textContent=text("failed");}}
   finally{busy=false;next.disabled=false;countries.disabled=false;}
  };
 }
 async function refresh(){
  if(choosing){await showProviders();return;}
  const request=++version;
  const value=await options.actions.review();
  if(dead||request!==version)return;
  state=value;const next=JSON.stringify(value);
  if(next!==fingerprint){fingerprint=next;render(value);}
  availability();
 }
 root.append(status,error);void refresh().catch(()=>{if(!dead)error.textContent=text("failed");});
 const timer=setInterval(()=>{availability();},1000);
 const poll=setInterval(()=>{if(!busy&&!dead&&state?.status==="PENDING"&&document.visibilityState!=="hidden")void refresh().catch(()=>{error.textContent=text("failed");});},10000);
 return {refresh,destroy(){dead=true;version++;clearInterval(timer);clearInterval(poll);root.querySelectorAll("input").forEach(i=>{i.value="";});root.remove();}};
}
