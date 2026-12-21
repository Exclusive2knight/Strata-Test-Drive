function openApp(id,extra={}){return act('phone.openApp',{id,...extra}).then(result=>{if(result?.demo&&APP.routes[id])location.href=APP.routes[id];return result;});}
function chooseDestination(uber=false){openModal(uber?'Where to?':'Choose a destination',`<div class="destination-options">${pois.map(p=>row(p[0],p[1],p[2],'',`data-ui="${uber?'uberSetDestination':'destination'}" data-value="${p[0]}"`)).join('')}</div>`);}
function composeMail(reply){const mail=model.mail.find(m=>m.id===reply);openModal(reply?'Reply':'New Message',formFields(field('To','to','text',mail?mail.from:'', 'required maxlength="100"')+field('Subject','subject','text',mail?'Re: '+mail.subject:'','required maxlength="120"')+`<label class="field-label">Message<textarea name="body" rows="6" required></textarea></label>`,'Send','mail'));}
function alarmForm(){openModal('Add Alarm',formFields(field('Time','time','time','07:00','required')+field('Label','label','text','Alarm','maxlength="60"'),'Save alarm','alarm'));}
function transferForm(){openModal('Transfer money',formFields(selectField('To','to',['Savings','Checking','Maya Brooks','Jordan Ellis'])+field('Amount','amount','number','','min="0.01" step="0.01" required')+`<p class="helper">Available game funds ${cash(C.available(model))}</p>`,'Transfer','transfer'));}
function accountInfo(title,text){openModal(title,`<div class="info-panel">${I('info',38)}<h3>${esc(title)}</h3><p>${text}</p></div>`);}
const uiActions={
 gPlace:v=>{const p=(model.gx&&model.gx.places||[]).find(x=>String(x.i)===String(v));if(!p)return;openModal(esc(p.name),`<p class="muted">${esc(p.d)} · ${esc(p.sub)}</p><div class="g-report-grid">${button('game.act',I('navigate',16)+' Go',{a:'navplace',v:String(p.i)},'primary')}${button('game.act','🏠 Set as Home',{a:'g_set',v:'home:'+p.i},'secondary')}${button('game.act','💼 Set as Work',{a:'g_set',v:'work:'+p.i},'secondary')}${button('game.act','⭐ Save',{a:'g_set',v:'fav:'+p.i},'secondary')}</div>`);}, /* game edit */
 gAddStop:()=>{ui.gStop=!ui.gStop;ui.search='';render();}, /* game edit */
 gLayers:()=>openModal('Map type',`<div class="g-report-grid">${[['def','Default'],['sat','Satellite'],['ter','Terrain']].map(([k,n])=>button('game.act',n,{a:'nx',v:'lay:'+k},model.gx&&model.gx.layer===k?'primary':'secondary')).join('')}</div>`), /* game edit */
 gReport:()=>openModal('Report',`<div class="g-report-grid">${(model.gx&&model.gx.reports||[]).map(r=>button('game.act',esc(r),{a:'g_rep',v:r},'secondary')).join('')}</div>`), /* game edit */
 close:closeModal,scrim:e=>{if(e.target.classList.contains('scrim'))closeModal();},
 tab:(v)=>{ui.tab=v;ui.search='';ui.page='home';ui.storeApp=null;render();document.querySelector('#main-scroll')?.scrollTo(0,0);},
 back:()=>{ui.page='home';render();},
 transfer:transferForm,
 payBill:()=>openModal('Pay bills',model.bills.map(b=>`<div class="bill-row"><span><b>${b.name}</b><small>${b.paid?'Paid':'Due '+b.due}</small></span><strong>${cash(b.amount)}</strong>${b.paid?I('check'):button('bank.payBill','Pay',{id:b.id},'small-button')}</div>`).join('')),
 bankInfo:()=>accountInfo('Northline','Your in-game accounts are ready. Checking •• 4821 · Savings •• 0917. Your recent activity and bills are available here.'),
 bankCard:()=>openModal('Northline Debit',`<div class="payment-card northline-card static"><span>NORTHLINE</span><b>Debit</b><strong>•••• 4821</strong><small>MISSION DRIVER</small></div><div class="plain-row"><span>Card status</span><b class="positive">Active</b></div><div class="plain-row"><span>Available balance</span><b>${cash(C.available(model))}</b></div><p class="helper">A game payment card linked to Northline Checking.</p>`),
 walletOpen:()=>openApp('wallet'),pass:()=>{ui.page='pass';render();},key:()=>{closeModal();ui.page='key';render();},
 walletAdd:()=>openModal('Add to Wallet',row('Payment card','Your Northline card is already added','card','',`data-ui="bankCard"`)+row('Transit pass','Top up Strata Transit','ticket','',`data-ui="transitTopup"`)+row('Car key','Open your garage key','key','',`data-ui="key"`)),
 transitTopup:()=>openModal('Add transit money',formFields(field('Amount','amount','number','10','min="5" max="200" step="0.01" required'),'Add money','topup')),
 zoom:v=>{ui.zoom=Math.max(.8,Math.min(2.2,ui.zoom+(v==='+'?.2:-.2)));render();},
 recenter:()=>{ui.panX=0;ui.panY=0;ui.zoom=1;render();},
 mapCategory:v=>{ui.mapCategory=v;ui.search=v==='fuel'?'Service':v==='charge'?'Garage':'Hotel';ui.page='home';render();},
 destination:v=>{ui.destination=v;ui.page='route';closeModal();render();},
 travelMode:v=>{ui.mode=v;render();},
 stopRoute:async()=>{if(model.navigation)await act('navigation.stop');ui.page='home';render();},
 report:()=>openModal('Report on the road',`<div class="report-grid">${['Traffic','Police','Hazard','Road closure'].map(t=>button('maps.report',I(t==='Hazard'?'flag':'car',30)+`<span>${t}</span>`,{type:t},'report-item')).join('')}</div><p class="helper">Report a condition to Mission Strata.</p>`),
 musicTab:v=>{ui.likedOnly=false;ui.musicPage=v;ui.search='';ui.page='home';render();},
 player:()=>{ui.page='player';render();},
 track:async v=>{await act('music.update',{track:Number(v),position:0,playing:true},'Playing preview');syncAudio();},
 playlist:()=>{ui.likedOnly=false;ui.musicPage='library';render();},likedMusic:()=>{ui.likedOnly=true;ui.musicPage='library';render();},
 musicOptions:()=>openModal('Track options',button('music.like',I('heart')+' '+(model.music.liked.includes(model.music.track)?'Remove from Favorites':'Add to Favorites'),{track:model.music.track},'menu-action')+uib('musicQueue',I('list')+' Playing next','','menu-action')),
 musicQueue:()=>openModal('Playing Next',trackList([0,1,2,3,4])),
 musicAccount:()=>accountInfo('Strata Sessions','Original in-game preview tracks. Playback controls and volume are ready to connect to your game’s music player.'),
 digit:v=>{if(ui.dial.length<24)ui.dial+=v;beep();render();},
 backspace:()=>{ui.dial=ui.dial.slice(0,-1);render();},
 addDialContact:()=>openModal('New contact',formFields(field('Name','name','text','','required maxlength="60"')+field('Phone','number','tel',ui.dial,'required maxlength="30"'),'Save contact','contact')),
 addContact:()=>openModal('New contact',formFields(field('Name','name','text','','required maxlength="60"')+field('Phone','number','tel','','required maxlength="30"'),'Save contact','contact')),
 contact:v=>{const c=model.contacts.find(c=>c.id===v);if(!c)return;openModal(c.name,`<div class="contact-detail">${avatar(c.name,c.color)}<h2>${esc(c.name)}</h2><p>${esc(c.number)}</p>${button('phone.call',I('phone')+' Call',{number:c.number,name:c.name},'primary')}${uib('messageContact','Message',c.id,'secondary')}</div>`);},
 phoneInfo:v=>accountInfo('Call details',esc(v)+' · Mission Strata phone'),
 recentFilter:v=>{ui.recentFilter=v;render();},
 callKeypad:()=>openModal('Keypad',`<div class="keypad compact-keypad">${['1','2','3','4','5','6','7','8','9','*','0','#'].map(n=>uib('callTone',n,n)).join('')}</div>`),callTone:beep,
 messageContact:v=>{const c=model.contacts.find(c=>c.id===v);openModal('New message',formFields(`<input type="hidden" name="id" value="${c.id}">`+field('To','name','text',c.name,'required')+`<label class="field-label">Message<textarea name="text" rows="4" required></textarea></label>`,'Send','newMessage'));},
 newMessage:()=>openModal('New message',formFields(field('To','name','text','','required maxlength="60"')+`<label class="field-label">Message<textarea name="text" rows="4" required></textarea></label>`,'Send','newMessage')),
 thread:async v=>{ui.thread=v;ui.page='thread';await act('messages.read',{id:v},'Conversation opened');render();document.querySelector('#conversation')?.scrollTo(0,100000);},
 messageBack:()=>{ui.page='home';render();},
 messageAttach:()=>openModal('Add to message',uib('attachLocation',I('pin')+' Location','','menu-action')+uib('attachPhoto',I('photos')+' Photo','','menu-action')),
 attachLocation:()=>{closeModal();const el=document.querySelector('#message-text');if(el)el.value='I’m at Strata Central Garage.';},
 attachPhoto:()=>{closeModal();const el=document.querySelector('#message-text');if(el)el.value='📷 Shared a Mission Strata capture.';},
 mailboxes:()=>openModal('Mailboxes',uib('inbox',I('mail')+' Inbox','','menu-action')+uib('sentMail',I('send')+' Sent','','menu-action')),
 inbox:()=>{ui.tab='home';ui.page='home';closeModal();render();},sentMail:()=>{ui.tab='sent';ui.page='home';closeModal();render();},
 composeMail:()=>composeMail(),replyMail:v=>composeMail(v),
 email:async v=>{ui.mail=v;ui.page='email';if(model.mail.some(m=>m.id===v))await act('mail.read',{id:v},'Message opened');render();},
 mailBack:()=>{ui.page='home';render();},
 mailCategory:v=>{ui.mailCategory=v;ui.search=v==='Transactions'?'Northline':v==='Updates'?'Mission':'';render();},
 weatherCities:()=>openModal('Weather locations',`<div class="weather-city-list">${['Dearborn','Strata Central','Harbor Crest','Airport District'].map(city=>button('weather.city',`<span><b>${city}</b><small>Partly cloudy</small></span><strong>32°</strong>`,{city},'weather-city')).join('')}</div>`),
 weatherInfo:()=>openModal('Weather options',button('weather.applyToGame','Apply this forecast to game weather',{condition:'partlyCloudy',temperatureF:32},'primary')+`<p class="helper">Forecast values are demo game data.</p>`),
 clockTab:v=>{ui.clock=v;render();},addAlarm:alarmForm,
 deleteAlarm:v=>openModal('Delete alarm?',button('clock.alarm.delete','Delete alarm',{id:v},'primary danger')),
 monthPrev:()=>{ui.month--;if(ui.month<0){ui.month=11;ui.year--;}ui.day=1;render();},
 monthNext:()=>{ui.month++;if(ui.month>11){ui.month=0;ui.year++;}ui.day=1;render();},
 day:v=>{ui.day=Number(v);render();},
 addEvent:()=>{const date=`${ui.year}-${String(ui.month+1).padStart(2,'0')}-${String(ui.day).padStart(2,'0')}`;openModal('New Event',formFields(field('Title','title','text','','required maxlength="100"')+field('Date','date','date',date,'required')+field('Time','time','time','12:00','required'),'Add','event'));},
 event:v=>{const e=model.events.find(e=>e.id===v);if(e)openModal(e.title,`<p>${e.date} at ${e.time}</p><p>Mission Strata calendar</p>${button('calendar.delete','Delete event',{id:e.id},'primary danger')}`);},
 calendarToday:()=>{const d=gameNow();ui.year=d.getFullYear();ui.month=d.getMonth();ui.day=d.getDate();render();},
 calendarList:()=>accountInfo('Calendars','Personal · Vehicle maintenance · Work shifts. All events are stored for your game phone.'),
 calendarInbox:()=>accountInfo('Calendar Inbox','No pending invitations. New game event invitations can be supplied through the state API.'),
 photo:v=>{ui.photo=v;render();},photoBack:()=>{ui.photo=null;render();},
 photoDelete:v=>openModal('Delete photo?',button('photos.delete','Delete from library',{id:v},'primary danger')),
 photoInfo:()=>accountInfo('Photo information','December 21, 2026 · Mission Strata. Demo factory reference photo; your game can supply its own captures.'),
 allPhotos:()=>{ui.tab='home';render();},favoritesPhotos:()=>{closeModal();ui.tab='favorites';render();},
 selectPhotos:()=>openModal('Photo library',`<p>${model.photos.length} photos · ${model.photos.filter(p=>p.favorite).length} favorites</p>${uib('favoritesPhotos','View favorites','','primary')}`),
 settingPage:v=>{ui.page=v;render();},settingsBack:()=>{ui.page='home';render();},
 setDark:v=>act('settings.change',{key:'dark',value:v==='true'}),testTone:beep,
 googleAccount:()=>accountInfo('Mission Driver','Your game search profile. Saved items stay on this device; no Google sign-in is required.'),
 voiceSearch:()=>openModal('Search by voice',formFields(field('What would you like to find?','query','text','','required'),'Search','google')),
 googlePrompt:v=>{if(v==='weather')openApp('weather');else if(v==='nearby'){ui.googleQuery='places nearby';render();}else accountInfo('Translate','Game translation preview: “Hello” → “Hola” · “Thank you” → “Gracias”.');},
 searchType:v=>{ui.searchType=v;if(v==='Maps')openApp('googlemaps');else{render();if(v!=='All')notify(v+' results shown for the game catalog');}},
 searchResult:async v=>{if(APP.id==='browser'){await act('browser.navigate',{url:v});}else{const id=appCatalog.find(a=>v.includes(a[0]))?.[0]||'maps';openApp(id,{url:v});}},
 discoverInfo:()=>accountInfo('Discover','Stories and suggestions tailored to your Mission Strata world.'),
 discoverRoute:()=>openApp('maps'),
 googleTab:v=>{ui.tab=v;if(v==='saved')openModal('Saved',model.browser.bookmarks.map(b=>uib('searchResult',esc(b.title),b.url,'menu-action')).join('')||'<p>No saved pages yet. Use the browser bookmark button to add one.</p>');else if(v==='search')document.querySelector('#google-input')?.focus();else{ui.googleQuery='';render();}},
 browserReload:()=>{const el=document.querySelector('.browser-content');el?.classList.add('refreshing');setTimeout(()=>{el?.classList.remove('refreshing');notify('Page refreshed');},400);},
 browserHome:()=>act('browser.navigate',{url:'strata://start',title:'Start Page'}),
 browserShortcut:v=>act('browser.navigate',{url:'strata://'+v,title:appCatalog.find(a=>a[0]===v)?.[1]||v}),
 navigateUrl:v=>{closeModal();act('browser.navigate',{url:v});},
 browserTabs:()=>openModal('Tabs',`<div class="browser-tab-list">${model.browser.tabs.map(t=>`<div>${button('browser.switchTab',I('globe')+`<span>${esc(t.title)}</span>`,{id:t.id},'menu-action')}${button('browser.closeTab',I('close'),{id:t.id},'icon-btn')}</div>`).join('')}</div>${button('browser.newTab',I('plus')+' New tab',{},'primary')}`),
 browserBookmarks:()=>openModal('Bookmarks',model.browser.bookmarks.map(b=>uib('navigateUrl',I('book')+' '+esc(b.title),b.url,'menu-action')).join('')||'<p>Tap the share icon to save a bookmark.</p>'),
 browserMenu:()=>openModal('Browser menu',button('browser.newTab',I('plus')+' New tab',{},'menu-action')+button('browser.bookmark',I('star')+' Add bookmark',{},'menu-action')+uib('browserBookmarks',I('book')+' Bookmarks','','menu-action')+uib('browserHome',I('home')+' Start page','','menu-action')),
 stock:v=>{ui.stock=v;render();document.querySelector('.stock-detail')?.scrollIntoView({block:'nearest',behavior:'smooth'});},
 stockPeriod:v=>{ui.stockPeriod=v;render();},
 stockInfo:()=>accountInfo('Stocks','Simulated market quotes for Mission Strata. Search symbols and add or remove them from your watchlist.'),
 tuning:()=>{ui.page='tuning';render();},
 vehicleDetails:v=>{const c=car(v);openModal(c.name,carImage(v)+`<div class="plain-row"><span>Reference price</span><b>${cash(c.price)}</b></div><div class="plain-row"><span>Condition</span><b>Excellent</b></div>${model.ownedCars.includes(v)?button('garage.sell','Sell for '+cash(Math.round(c.price*.72)),{id:v},'primary danger'):button('garage.buy','Buy · '+cash(c.price),{id:v},'primary')}`);},
 garageInfo:()=>accountInfo('Your garage',model.ownedCars.length+' owned vehicles. Buy and sell with game money. Tuning controls call the game adapter so they can modify your actual driving vehicle.'),
 jobsHelp:()=>accountInfo('Driver support','Accept an available job, follow the pickup route, then complete the delivery in Mission Strata. Standalone previews include a demo completion button.'),
 placeBid:()=>openModal('Place a bid',formFields(field('Your bid','amount','number',model.auction.bid+100,`min="${model.auction.bid+100}" step="100" required`)+`<p class="helper">Funds are reserved while you are the highest bidder.</p>`,'Confirm bid','bid')),
 auctionInfo:()=>accountInfo('Auction details','Bids use game funds. The highest bidder’s funds are held until the auction ends. Winning a demo auction adds its vehicle to Garage.'),
 lottoNumber:v=>{const n=Number(v);if(ui.selectedNumbers.includes(n))ui.selectedNumbers=ui.selectedNumbers.filter(x=>x!==n);else if(ui.selectedNumbers.length<6)ui.selectedNumbers.push(n);else notify('Choose up to six numbers');render();},
 quickPick:()=>{ui.selectedNumbers=[];while(ui.selectedNumbers.length<6){const n=Math.floor(Math.random()*49)+1;if(!ui.selectedNumbers.includes(n))ui.selectedNumbers.push(n);}render();},
 lotteryInfo:()=>accountInfo('Strata Lotto','Six numbers from 1–49. Match 3: $20 · Match 4: $250 · Match 5: $5,000 · Match 6: $1,250,000. All tickets and prizes use game money only.'),
 uberDestination:()=>chooseDestination(true),
 uberSetDestination:v=>{ui.destination=v;ui.page='ride';closeModal();render();},rideType:v=>{ui.rideType=v;render();},
 uberSchedule:()=>openModal('Reserve a ride',formFields(field('Destination','destination','text','Airport Terminal','required')+field('Pickup date','date','date','2026-12-22','required')+field('Pickup time','time','time','09:00','required'),'Preview ride','reserveRide')),
 uberHelp:()=>accountInfo('Uber in Mission Strata','Choose a destination, select a ride and confirm. The game hook handles driver dispatch and arrival. No real Uber trip is requested.'),
 uberPreferences:()=>accountInfo('Ride preferences','Quiet ride · Standard temperature · Northline game card •• 4821'),
 openRental:()=>openApp('rental'),
 rentalFilter:v=>{ui.rentalFilter=v;render();},
 reserveRental:v=>openModal('Reserve '+car(v).name,carImage(v)+formFields(`<input type="hidden" name="id" value="${v}">`+field('Days','days','number','1','min="1" max="14" required')+`<p class="helper">${cash(v==='rivian'?145:v==='bmw'?110:75)} per day · pickup at Central Garage</p>`,'Reserve with game funds','rental')),
 rentalDates:()=>openModal('Rental dates',`<p>Choose a vehicle, then select a rental from 1 to 14 days. Pickup is at Strata Central Garage.</p>${uib('close','Choose a car','','primary')}`),
 rentalHelp:()=>accountInfo('Rent-A-Car','Daily game rentals from $75. Automatic transmission, clean vehicles and easy pickup at Central Garage.'),
 storeApp:v=>{ui.storeApp=v;render();document.querySelector('#main-scroll')?.scrollTo(0,0);},
 storeBack:()=>{ui.storeApp=null;render();},
 storeAccount:()=>accountInfo('App account','Mission Driver · '+model.installed.length+' game apps installed. Installs and removals are routed through the game action API.')
};
document.addEventListener('click',async e=>{
 const actionEl=e.target.closest('[data-act]');if(actionEl){e.preventDefault();let p={};try{p=JSON.parse(actionEl.dataset.p||'{}');}catch{notify('Invalid control',true);return;}const name=actionEl.dataset.act;
  if(name==='phone.openApp'){openApp(p.id,p);return;}
  if(name==='photos.share'){const ok=await act(name,p,'Photo ready to share');if(ok)openModal('Share photo',uib('shareToMessages',I('messages')+' Messages','','menu-action')+uib('shareToMail',I('mail')+' Mail','','menu-action'));return;}
  const ok=await act(name,p);if(ok){if(['bank.payBill','maps.report','phone.call','weather.city','calendar.delete','photos.delete','garage.sell','garage.buy','browser.switchTab','browser.newTab','browser.closeTab','browser.bookmark'].includes(name))closeModal();if(name==='mail.delete'){ui.page='home';ui.mail=model.mail[0]?.id;closeModal();render();}if(name.startsWith('music.'))syncAudio();if(name==='lottery.buy')ui.selectedNumbers=[];render();}return;
 }
 const el=e.target.closest('[data-ui]');if(!el)return;const key=el.dataset.ui;if(key==='scrim'&&e.target!==el)return;e.preventDefault();
 if(key==='shareToMessages')return openApp('messages');if(key==='shareToMail')return openApp('mail');
 if(key==='scrim'){closeModal();return;}const handler=uiActions[key];if(handler)await handler(el.dataset.value,e);else notify('Control unavailable',true);
});
document.addEventListener('input',e=>{
 const el=e.target;
 if(['search','map-search-input','browser-start-search'].includes(el.id)){if(el.id==='browser-start-search')return;ui.search=el.value;render();}
 if(APP.id==='settings'&&el.id==='search'){const q=el.value.toLowerCase();document.querySelectorAll('.setting-toggle,.settings-card>.list-row').forEach(row=>row.hidden=!row.textContent.toLowerCase().includes(q));}
 if(el.id==='power-input')document.querySelector('#power-label').textContent=el.value+' hp';
 if(el.dataset.setting==='music.position'){document.querySelectorAll('[data-live="music-time"]').forEach(x=>x.textContent=duration(Number(el.value)*1000));}
});
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeModal();if(e.key==='Enter'&&e.target.id==='browser-start-search'){e.preventDefault();navigateAddress(e.target.value);}if(e.key==='Tab'&&modal){const items=[...document.querySelectorAll('.sheet button,.sheet input,.sheet textarea,.sheet select')].filter(x=>!x.disabled),first=items[0],last=items.at(-1);if(e.shiftKey&&document.activeElement===first){e.preventDefault();last?.focus();}else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first?.focus();}}});
document.addEventListener('change',async e=>{const key=e.target.dataset.setting;if(!key)return;const value=Number(e.target.value);if(key.startsWith('settings.'))await act('settings.change',{key:key.split('.')[1],value});else if(key.startsWith('music.')){await act('music.update',{[key.split('.')[1]]:value});syncAudio();}});
async function navigateAddress(raw){raw=String(raw).trim();if(!raw)return;let url=raw;if(!/^[a-z][a-z0-9+.-]*:/i.test(raw))url=raw.includes('.')&&!raw.includes(' ')?'https://'+raw:'search:'+raw;await act('browser.navigate',{url,title:raw},'Page opened');}
document.addEventListener('submit',async e=>{const form=e.target.closest('[data-form]');if(!form)return;e.preventDefault();const d=Object.fromEntries(new FormData(form));let ok=false;
 switch(form.dataset.form){
 case 'transfer':ok=await act('bank.transfer',{to:d.to,amount:Number(d.amount)});break;
 case 'topup':ok=await act('wallet.topUp',{amount:Number(d.amount)});break;
 case 'contact':ok=await act('contacts.add',d);break;
 case 'message':ok=await act('messages.send',{id:ui.thread,text:d.text});if(ok){const input=document.querySelector('#message-text');if(input)input.value='';document.querySelector('#conversation')?.scrollTo(0,100000);}return;
 case 'newMessage':ok=await act('messages.send',d);if(ok){ui.thread=(model.messages.find(t=>t.id===d.id||t.name===d.name)||model.messages[0]).id;ui.page='thread';}break;
 case 'mail':ok=await act('mail.send',d);break;
 case 'alarm':ok=await act('clock.alarm.add',d);break;
 case 'timer':{const seconds=Number(d.minutes||0)*60+Number(d.seconds||0);ok=await act('clock.timer.start',{seconds});break;}
 case 'event':ok=await act('calendar.add',d);break;
 case 'google':ui.googleQuery=String(d.query||'').trim();ok=await act('search.query',{query:ui.googleQuery});break;
 case 'browser':await navigateAddress(d.url);return;
 case 'tuning':ok=await act('garage.tune',{power:Number(d.power),suspension:d.suspension,traction:'traction'in d});if(ok)ui.page='home';break;
 case 'bid':ok=await act('auction.bid',{amount:Number(d.amount)});break;
 case 'reserveRide':ui.destination=d.destination;ui.page='ride';ok=await act('calendar.add',{title:'Reserved ride to '+d.destination,date:d.date,time:d.time});break;
 case 'rental':ok=await act('rental.reserve',{id:d.id,days:Number(d.days)});if(ok)ui.tab='bookings';break;
 case 'game':ok=await act('game.form',d);if(ok&&d._a==='gg')ui.search='';break; /* game edit */
 }
 if(ok){closeModal();render();}
});
let dragging=null;
document.addEventListener('pointerdown',e=>{if(!e.target.closest('.map-art')||e.target.closest('button'))return;dragging={x:e.clientX,y:e.clientY,px:ui.panX,py:ui.panY};e.target.closest('.map-stage')?.setPointerCapture?.(e.pointerId);});
document.addEventListener('pointermove',e=>{if(!dragging)return;ui.panX=Math.max(-250,Math.min(250,dragging.px+e.clientX-dragging.x));ui.panY=Math.max(-250,Math.min(250,dragging.py+e.clientY-dragging.y));const g=document.querySelector('#map-layer');if(g)g.setAttribute('transform',`translate(${ui.panX},${ui.panY}) scale(${ui.zoom})`);});
document.addEventListener('pointerup',()=>dragging=null);
render();
