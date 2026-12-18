if(parent!==window){
 const pages=/^(rivian|r1s|r1t|r2|build|compare|inventory|offers|charging|technology|autonomy)\.html$/;
 const post=(type,data)=>parent.postMessage({type,...data},location.origin);
 document.addEventListener('click',e=>{const a=e.target.closest('a[href]');if(!a)return;const u=new URL(a.href,location.href);if(u.origin!==location.origin){a.target='_blank';a.rel='noopener';return}const raw=u.pathname.split('/').pop();const file=raw.endsWith('.html')?raw:raw+'.html';if(pages.test(file)&&!(u.pathname===location.pathname&&u.hash)){e.preventDefault();post('navigate',{route:{brand:'rivian',legacy:file+u.search+u.hash}})}},true);
 addEventListener('load',()=>!/\/build(?:\.html)?$/.test(location.pathname)&&post('location',{route:{brand:'rivian',legacy:location.pathname.split('/').pop().replace(/(?:\.html)?$/,'.html')+location.search}}));
}
