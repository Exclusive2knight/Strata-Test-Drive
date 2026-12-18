/** Same-origin in-game AutoBrowser overlay. No engine, payment, or car assets included. */
export function normalizeBuild(raw){
 if(!raw||typeof raw!=='object'||typeof raw.brand!=='string'||typeof raw.model!=='string')throw Error('Invalid vehicle build.');
 const text=(v,max=200)=>typeof v==='string'?v.slice(0,max):'';
 const state=raw.state||{};
 return{schemaVersion:1,brand:text(raw.brand,70),model:text(raw.model,120),modelName:text(raw.modelName),year:raw.year??null,options:{trim:text(state.trim),paint:text(state.paint),wheel:text(state.wheel),interior:text(state.interior)},requests:{exterior:text(state.exteriorRequest),interior:text(state.interiorRequest),notes:text(state.notes,2000)},factoryCodes:Array.isArray(raw.factoryCodes)?raw.factoryCodes.filter(c=>typeof c==='string').slice(0,100):[],referenceEstimate:raw.estimate&&Number.isFinite(raw.estimate.amount)?{amount:raw.estimate.amount,requiresQuote:!!raw.estimate.unknown}:null};
}
/** Map manufacturer IDs to installed game assets. Never use website prices as game currency. */
export function mapBuild(build,mapping){
 const record=mapping[build.brand+'/'+build.model];
 if(!record?.vehicle)throw Error('This vehicle needs to be installed and mapped in your game first.');
 const result={vehicle:record.vehicle,options:{},manufacturerBuild:build};
 for(const key of['trim','paint','wheel','interior']){const value=build.options[key];if(value){const target=record[key]?.[value];if(!target)throw Error('The selected '+key+' needs a game asset mapping.');result.options[key]=target}}
 return result;
}
export function createDealership({src=new URL('../index.html',import.meta.url).href,onBuild,setPaused=()=>{}}={}){
 if(typeof onBuild!=='function')throw Error('Provide an onBuild callback to connect your vehicle system.');
 const url=new URL(src,location.href);if(url.origin!==location.origin)throw Error('Host AutoBrowser with your game on the same origin.');url.searchParams.set('embed','strata');
 const dialog=document.createElement('dialog'),frame=document.createElement('iframe'),style=document.createElement('style');
 dialog.className='strata-dealer-overlay';dialog.setAttribute('aria-label','Vehicle dealership');frame.title='AutoBrowser dealership';dialog.append(frame);style.textContent='.strata-dealer-overlay{position:fixed;inset:0;width:100vw;max-width:100vw;height:100dvh;max-height:100dvh;margin:0;padding:0;border:0;background:#101214;overflow:hidden}.strata-dealer-overlay::backdrop{background:#000c}.strata-dealer-overlay iframe{display:block;width:100%;height:100%;border:0}';document.head.append(style);document.body.append(dialog);
 let busy=false,previous,loaded=false;
 function close(){if(dialog.open)dialog.close()}
 const send=message=>frame.contentWindow?.postMessage({type:'strata:result',message},location.origin);
 async function receive(e){if(e.origin!==location.origin||e.source!==frame.contentWindow||!dialog.open)return;const d=e.data;if(d?.type==='strata:close'){close();return}if(d?.type!=='strata:vehicle-build'||d.version!==1||busy)return;busy=true;try{const build=normalizeBuild(d.build);const result=await onBuild(build);if(result===false)throw Error('This build is not available in your game.');send('Build applied in your game.');close()}catch(error){send(error?.message||'The game could not apply this configuration.')}finally{busy=false}}
 addEventListener('message',receive);dialog.addEventListener('cancel',e=>{e.preventDefault();close()});dialog.addEventListener('close',()=>{setPaused(false);previous?.focus?.({preventScroll:true})});
 return{open({brand,model}={}){previous=document.activeElement;setPaused(true);if(!loaded){if(brand)url.hash=brand+'/builder/'+(model||'');frame.src=url.href;loaded=true}if(!dialog.open)dialog.showModal()},close,destroy(){close();removeEventListener('message',receive);dialog.remove();style.remove()}};
}
