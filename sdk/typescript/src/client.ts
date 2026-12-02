// Generated from api/gateway.openapi.json. Do not edit.
import type {components} from "./schema.js";
import {Transport,encodeId} from "./transport.js";
export type Schemas=components["schemas"];
export class GatewayClient extends Transport {
 listOfferings(signal?:AbortSignal):Promise<Schemas["Catalogue"]>{
  return this.request("GET","/v1/catalog/offerings",undefined,null,"Catalogue",signal);
 }
 openCorrectionCase(id:string,body:Schemas["OpenCase"],signal?:AbortSignal):Promise<Schemas["CaseOpened"]>{
  return this.request("POST","/v1/disputes/"+encodeId(id)+"/correction-case",body,"OpenCase","CaseOpened",signal);
 }
 getProviderOptions(id:string,body:Schemas["ProviderOptionsRequest"],signal?:AbortSignal):Promise<Schemas["ProviderChoices"]>{
  return this.request("POST","/v1/cases/"+encodeId(id)+"/provider-options",body,"ProviderOptionsRequest","ProviderChoices",signal);
 }
 selectProvider(id:string,body:Schemas["ProviderChoice"],signal?:AbortSignal):Promise<Schemas["ProviderSelected"]>{
  return this.request("POST","/v1/cases/"+encodeId(id)+"/provider-choice",body,"ProviderChoice","ProviderSelected",signal);
 }
 getProviderLink(id:string,signal?:AbortSignal):Promise<Schemas["ProviderLink"]>{
  return this.request("GET","/v1/cases/"+encodeId(id)+"/provider-link",undefined,null,"ProviderLink",signal);
 }
 openCase(body:Schemas["OpenCase"],signal?:AbortSignal):Promise<Schemas["CaseOpened"]>{
  return this.request("POST","/v1/cases",body,"OpenCase","CaseOpened",signal);
 }
 requestConsent(id:string,body:Schemas["SelectConsent"],signal?:AbortSignal):Promise<Schemas["CaseStatus"]>{
  return this.request("POST","/v1/cases/"+encodeId(id)+"/consent",body,"SelectConsent","CaseStatus",signal);
 }
 getConsentStatus(id:string,signal?:AbortSignal):Promise<Schemas["CaseStatus"]>{
  return this.request("GET","/v1/cases/"+encodeId(id)+"/consent-status",undefined,null,"CaseStatus",signal);
 }
 reviewConsent(id:string,signal?:AbortSignal):Promise<Schemas["ConsentReview"]>{
  return this.request("GET","/v1/cases/"+encodeId(id)+"/consent-review",undefined,null,"ConsentReview",signal);
 }
 selectContact(id:string,body:Schemas["ContactSelection"],signal?:AbortSignal):Promise<Schemas["CaseStatus"]>{
  return this.request("POST","/v1/cases/"+encodeId(id)+"/contact",body,"ContactSelection","CaseStatus",signal);
 }
 approveConsent(id:string,body:Schemas["VerifyCode"],signal?:AbortSignal):Promise<Schemas["CaseStatus"]>{
  return this.request("POST","/v1/cases/"+encodeId(id)+"/consent/verify",body,"VerifyCode","CaseStatus",signal);
 }
 emailFallback(id:string,body:Schemas["EmailFallback"],signal?:AbortSignal):Promise<Schemas["CaseStatus"]>{
  return this.request("POST","/v1/cases/"+encodeId(id)+"/consent/email-fallback",body,"EmailFallback","CaseStatus",signal);
 }
 resendConsent(id:string,body:Schemas["VerifyCase"],signal?:AbortSignal):Promise<Schemas["CaseStatus"]>{
  return this.request("POST","/v1/cases/"+encodeId(id)+"/consent/resend",body,"VerifyCase","CaseStatus",signal);
 }
 declineConsent(id:string,signal?:AbortSignal):Promise<Schemas["CaseStatus"]>{
  return this.request("POST","/v1/cases/"+encodeId(id)+"/decline",undefined,null,"CaseStatus",signal);
 }
 verifyCase(id:string,body:Schemas["VerifyCase"],signal?:AbortSignal):Promise<Schemas["Verification"]>{
  return this.request("POST","/v1/cases/"+encodeId(id)+"/verify",body,"VerifyCase","Verification",signal);
 }
 verifyProgram(body:Schemas["VerifyReference"],signal?:AbortSignal):Promise<Schemas["Verification"]>{
  return this.request("POST","/v1/verify/program",body,"VerifyReference","Verification",signal);
 }
 verifySingle(body:Schemas["VerifyReference"],signal?:AbortSignal):Promise<Schemas["Verification"]>{
  return this.request("POST","/v1/verify",body,"VerifyReference","Verification",signal);
 }
 getReceiptEvidence(id:string,signal?:AbortSignal):Promise<Schemas["ReceiptEvidence"]>{
  return this.request("GET","/v1/receipts/"+encodeId(id)+"/evidence",undefined,null,"ReceiptEvidence",signal);
 }
 getReceipt(id:string,signal?:AbortSignal):Promise<Schemas["AnsweredItem"]>{
  return this.request("GET","/v1/receipts/"+encodeId(id)+"",undefined,null,"AnsweredItem",signal);
 }
 startConsent(body:Schemas["OpenCase"],signal?:AbortSignal):Promise<Schemas["CaseStatus"]>{
  return this.request("POST","/v1/consent/start",body,"OpenCase","CaseStatus",signal);
 }
 approveConsentCompat(id:string,body:Schemas["VerifyCode"],signal?:AbortSignal):Promise<Schemas["CaseStatus"]>{
  return this.request("POST","/v1/consent/"+encodeId(id)+"/verify",body,"VerifyCode","CaseStatus",signal);
 }
}
