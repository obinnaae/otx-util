// Bounded server-side HTTPS transport; never put Gateway credentials in a browser.
import {Ajv2020} from "ajv/dist/2020.js";
import {schema} from "./schemas.js";
import {GatewayError,errorForResponse} from "./errors.js";
const ajv=new Ajv2020({strict:false,validateFormats:false});
const validators=new Map(Object.keys(schema.schemas).map(name=>[name,ajv.compile({components:schema,$ref:"#/components/schemas/"+name})]));
export class TransportError extends GatewayError {
 constructor(readonly reason: "TIMEOUT"|"CANCELLED"|"NETWORK"|"RESPONSE_TOO_LARGE"){super(0,"CLIENT_TRANSPORT_ERROR");}
}
export class ProtocolError extends GatewayError {constructor(){super(0,"CLIENT_PROTOCOL_ERROR");}}
export function encodeId(id:string):string{
 if(!/^[A-Za-z0-9_:-]{3,128}$/.test(id)||!/[A-Za-z]/.test(id))throw new TypeError("Invalid scoped identifier.");
 return encodeURIComponent(id);
}
export class Transport {
 readonly #origin:string;
 readonly #token:string;
 readonly #timeout:number;
 readonly #fetch:typeof fetch;
 constructor(options:{baseUrl:string;token:string;timeoutMs?:number;fetch?:typeof fetch}){
  const url=new URL(options.baseUrl);
  if(url.protocol!=="https:"||url.username||url.password||url.search||url.hash||url.pathname!=="/")throw new TypeError("Use a trusted HTTPS Gateway origin.");
  if(!options.token||options.token.length>4096||/[\r\n]/.test(options.token))throw new TypeError("A bounded application credential is required.");
  const timeout=options.timeoutMs??20000;
  if(!Number.isSafeInteger(timeout)||timeout<=0||timeout>120000)throw new TypeError("Timeout must be 1–120000 milliseconds.");
  this.#origin=url.origin;this.#token=options.token;this.#timeout=timeout;this.#fetch=options.fetch??fetch;
 }
 protected async request<T>(method:string,path:string,body:unknown,requestSchema:string|null,responseSchema:string,signal?:AbortSignal):Promise<T>{
  if(requestSchema && !validators.get(requestSchema)?.(body))throw new TypeError("Request does not match the Gateway schema.");
  const timeout=AbortSignal.timeout(this.#timeout),combined=signal?AbortSignal.any([signal,timeout]):timeout;
  try{
   const response=await this.#fetch(this.#origin+path,{method,headers:{"Authorization":"Bearer "+this.#token,"Accept":"application/json",...(body===undefined?{}:{"Content-Type":"application/json"})},body:body===undefined?undefined:JSON.stringify(body),redirect:"error",cache:"no-store",signal:combined});
   if(!response.headers.get("content-type")?.toLowerCase().startsWith("application/json")){await response.body?.cancel();throw new ProtocolError();}
   const reader=response.body?.getReader();if(!reader)throw new ProtocolError();
   const chunks:Uint8Array[]=[];let size=0;
   try{while(true){const {done,value}=await reader.read();if(done)break;
    size+=value.length;if(size>262144){await reader.cancel();throw new TransportError("RESPONSE_TOO_LARGE");}chunks.push(value);
   }}finally{reader.releaseLock();}
   const bytes=new Uint8Array(size);let at=0;for(const chunk of chunks){bytes.set(chunk,at);at+=chunk.length;}
   let value:unknown;try{value=JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(bytes));}catch{throw new ProtocolError();}
   if(response.status>=400)throw errorForResponse(response.status,value);
   if(!response.ok||!validators.get(responseSchema)?.(value))throw new ProtocolError();
   return value as T;
  }catch(error){
   if(error instanceof GatewayError)throw error;
   throw new TransportError(timeout.aborted?"TIMEOUT":signal?.aborted?"CANCELLED":"NETWORK");
  }
 }
}
