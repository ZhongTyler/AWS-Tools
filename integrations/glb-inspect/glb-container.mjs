/** Shared GLB container validation for existing Node inspector and bounded browser preview. */
export function glbContainer(input){
 const bytes=input instanceof ArrayBuffer?new Uint8Array(input):ArrayBuffer.isView(input)?new Uint8Array(input.buffer,input.byteOffset,input.byteLength):null;
 if(!bytes||bytes.length<20)throw Error('Invalid GLB 2 header');const view=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
 if(view.getUint32(0,true)!==0x46546c67||view.getUint32(4,true)!==2||view.getUint32(8,true)!==bytes.length)throw Error('Invalid GLB 2 header');let document,binary;const chunks=[];
 for(let p=12;p<bytes.length;){if(p+8>bytes.length)throw Error('Truncated chunk header');const n=view.getUint32(p,true),kind=view.getUint32(p+4,true);if(n%4||p+8+n>bytes.length)throw Error('Invalid chunk length');const data=bytes.subarray(p+8,p+8+n);if(kind===0x4e4f534a){if(document)throw Error('Duplicate JSON chunk');document=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(data).trim());}if(kind===0x004e4942){if(binary)throw Error('Duplicate BIN chunk');binary=data;}chunks.push(kind);p+=8+n;}
 if(!document||document.asset?.version!=='2.0')throw Error('Missing glTF 2 document');return {document,binary,chunks};
}
