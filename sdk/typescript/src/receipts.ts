import {spawn} from "node:child_process";
export interface ReceiptTrust { publisherRoot:string;logRoot:string;environment:"sandbox"|"production";trustedReleases:string[];executable?:string }
export function verifyReceipt(bundle:unknown,receiptId:string,trust:ReceiptTrust):Promise<{status:string;receipt_id:string}> {
 const payload=JSON.stringify({bundle,receipt_id:receiptId,publisher_root:trust.publisherRoot,log_root:trust.logRoot,environment:trust.environment,trusted_releases:trust.trustedReleases});
 if(Buffer.byteLength(payload)>1048576)return Promise.reject(new Error("EVIDENCE_TOO_LARGE"));
 return new Promise((resolve,reject)=>{
  const child=spawn(trust.executable??"oc",["receipt","verify-bundle"],{stdio:["pipe","pipe","pipe"],shell:false});
  let output="";let failed=false;
  const fail=()=>{if(!failed){failed=true;child.kill();reject(new Error("EVIDENCE_VERIFIER_FAILED"));}};
  const timer=setTimeout(fail,10000);
  child.on("error",()=>{clearTimeout(timer);fail();});
  child.stdin.on("error",()=>{clearTimeout(timer);fail();});
  child.stdout.on("data",(b:Buffer)=>{output+=b.toString("utf8");if(Buffer.byteLength(output)>4096)fail();});
  child.stderr.resume();
  child.on("close",(code)=>{clearTimeout(timer);if(failed)return;if(code!==0){fail();return;}try{const value=JSON.parse(output);if(typeof value.status!=="string")throw new Error();resolve(value);}catch{fail();}});
  child.stdin.end(payload);
 });
}
