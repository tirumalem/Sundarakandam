{
/* spelling differs from book to book: tiruppavai, thiruppaavai and tirupāvai should all find the same text */
const fold=t=>t.toLowerCase().replace(/ṛ/g,'ri').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/([tdkgbpcj])h/g,'$1').replace(/sh/g,'s').replace(/zh/g,'l').replace(/w/g,'v').replace(/ee/g,'i').replace(/oo/g,'u').replace(/y/g,'i').replace(/(.)\1+/g,'$1');
/* the names of the categories a text stands in are searched with it */
const inLists={};Object.values(LISTS).forEach(l=>l.items.forEach(i=>{if(typeof i==='string')(inLists[i]=inLists[i]||[]).push(l.name)}));
const words=Object.fromEntries(Object.entries(WORKS).map(([id,w])=>[id,fold([w.en,w.what,id,...(inLists[id]||[])].join(' '))+' '+[w.h,w.kn].join(' ')]));
const size=id=>{const d=DOCS[WORKS[id].docs[0][0]];const n=d.parts.reduce((a,p)=>a+p[1],0);return n?`${n.toLocaleString('en')} ${d.count}`:''};
const has=(w,n)=>/\d/.test(w.what)||!n;
const link=(x,i)=>`<li><a href="${esc(x.url||x.to||'#stotras/'+x.list)}"${x.url?' target="_blank" rel="noopener"':''}><strong class="${x.list?'fo':''}">${esc(x.en)}</strong><em>${esc(x.what)}</em></a></li>`;
const row=(id,i)=>{if(typeof id!=='string')return link(id);const w=WORKS[id],n=size(id);return `<li><a href="read.html#${w.docs[0][0]}">${w.h?`<b>${esc(w.h)}${w.kn&&w.kn!==w.h?' · '+esc(w.kn):''}</b>`:''}<strong>${i?i+'. ':''}${esc(w.en)}</strong><em>${esc(w.what)}${has(w,n)?'':' '+n+'.'}</em></a>${w.docs.length>1?`<div class="vers">${w.docs.map(([d,l])=>`<a class="pill" href="read.html#${d}">${esc(l)}</a>`).join('')}</div>`:''}</li>`};
const block=(name,ids,num)=>ids.length?`<h2 class="grp">${esc(name)}<small>${ids.length} ${ids.length===1?'text':'texts'}</small></h2><ul class="list">${ids.map((id,i)=>row(id,num?i+1:0)).join('')}</ul>`:'';
/* the sankalpam for each date of the 41-day parayana, in the Sundara Kandam section and in the search */
const sankalpam=()=>{const d=parayana(),pill=(h,l,c='')=>`<a class="pill${c}" href="parayana.html${h}">${l}</a>`;
  return `<h2 class="grp">Sankalpam by date<small>41 days, December 13, 2026 to January 22, 2027</small></h2><ul class="list one"><li><a href="parayana.html${d?'':'#schedule'}"><b>ಸುಂದರಕಾಂಡ ಪಾರಾಯಣ ಸಂಕಲ್ಪ</b><strong>Sundara Kandam 41-day parayana sankalpam</strong><em>The full sankalpam for each day, with its tithi, nakshatra and sargas.</em></a><div class="vers">${d?pill('#day-'+d.n,`Today, day ${d.n}`,' solid'):''}${pill('#schedule','All 41 dates')}${pill('#shlokas','Opening and closing shlokas')}<a class="pill" href="sankalpam.html">Names for the sankalpam</a></div></li></ul>`};
/* the 4,000 in the 21 days of the Adhyayana Utsavam of December 2026 */
const ADH='2026-12-10',adhyayana=()=>{const d=dayHere(),n=Math.round((Date.UTC(d.y,d.m-1,d.d)-Date.parse(ADH))/864e5)+1;return n>0&&n<22?n:0};
const adhCard=()=>{const n=adhyayana();return `<h2 class="grp">Adhyayana Utsavam<small>21 days, December 10 to 30, 2026</small></h2><ul class="list one"><li><a href="adhyayana.html${n?'':'#schedule'}"><b>ಅಧ್ಯಯನ ಉತ್ಸವ · அத்யயன உற்சவம்</b><strong>The 4,000 day by day</strong><em>What to chant each day, with the taniyans, the closing verses and the sattrumurai.</em></a><div class="vers">${n?`<a class="pill solid" href="adhyayana.html#day-${n}">Today, day ${n}</a>`:''}<a class="pill" href="adhyayana.html#schedule">All 21 days</a></div></li></ul>`};
/* lists made for this site from passages of its texts (the number of a mantra is the running one of the reader): name, Kannada, what to know, and groups of [address, Kannada, name, what it is] */
const SETS={ashirvadam:['Ashirvadam','ಆಶೀರ್ವಾದ','Blessings said over the family at the end of a puja, homam or parayana, when prasadam and akshata are given. The elders or the priest say them, and the others answer ತಥಾಸ್ತು, may it be so.',
 [['Whole texts',[['venkateshvaraashiirvachanam','ವೇಂಕಟೇಶ ಆಶೀರ್ವಚನ','Venkatesha Ashirvachanam','The blessing for victory in every direction, health, children and wealth. The one ashirvadam text on prapatti.com.'],['svastivaachanam','ಸ್ವಸ್ತಿವಾಚನ','Svastivachanam','Vedic prayers for well-being and victory'],['ghoshashaanti','ಘೋಷ ಶಾಂತಿ','Ghosha Shanti','Vedic prayers for peace and a full life']]],
  ['Single blessings',[['braahmanam_1_07/6/77','ಶತಮಾನಂ ಭವತಿ','Shatamanam bhavati','A life of a hundred years with all its strength'],['udakashaanti/5/300','ನವೋನವೋ ಭವತಿ','Navo navo bhavati','Long life, new each day like the moon'],['venkateshvaraashiirvachanam/1/~9','ಶ್ರೀವರ್ಚಸ್ವಮಾಯುಷ್ಯಮಾರೋಗ್ಯಂ','Shrivarchasvam ayushyam arogyam','Splendour, long life, health, wealth and children'],['ghoshashaanti/1/26','ತಚ್ಚಕ್ಷುರ್ದೇವಹಿತಂ','Tachchakshur devahitam','May we see, live and be glad for a hundred autumns'],['ekaagnikaandam_01/9/84','ಸುಮಂಗಲೀರಿಯಂ ವಧೂಃ','Sumangalir iyam vadhuh','For a bride: come and see her, and wish her good fortune']]]]],
 vedasattru:['Vedic sattrumurai','ವೇದ ಶಾತ್ತುಮುರೈ','At the sattrumurai the beginning and the end of the Vedas are said for the whole. The passages are put together here in that order. No printed book with a fixed order was found, and goshtis differ, so follow your own.',
 [['The beginnings of the four Vedas',[['udakashaanti/1/1','ಅಗ್ನಿಮೀಳೇ ಪುರೋಹಿತಂ','Rig Veda: Agnimile purohitam','Its first mantra'],['udakashaanti/1/2','ಇಷೇ ತ್ವೋರ್ಜೇ ತ್ವಾ','Yajur Veda: Ishe tvorje tva','Its first mantra'],['udakashaanti/1/3','ಅಗ್ನ ಆಯಾಹಿ ವೀತಯೇ','Sama Veda: Agna ayahi vitaye','Its first mantra'],['udakashaanti/1/4','ಶಂ ನೋ ದೇವೀರಭಿಷ್ಟಯೇ','Atharva Veda: Shanno devir abhishtaye','Its first mantra']]],
  ['Suktams, where there is time',[['panchasuuktam','ಪಂಚಸೂಕ್ತ','Pancha Suktam','Purusha, Vishnu, Shri, Bhu and Nila Suktam, with Narayana Suktam']]],
  ['The end of the Vedas: the Upanishads',[['taittiriiyopanishat/16','ಭೃಗುವಲ್ಲೀ','Taittiriya Upanishad: Bhrigu Valli','Its last chapter'],['taittiriiyopanishat/16/125','ಅಹಮನ್ನಮಹಮನ್ನಂ','Aham annam','The closing song of the Bhrigu Valli alone, for a short sattrumurai'],['mahaanaaraayanopanishat_dra/4','ಮಹಾನಾರಾಯಣೋಪನಿಷತ್','Mahanarayana Upanishad: the end','Anuvakas 12 to 49, then the last ones on the page after it']]],
  ['Peace, flowers and blessing',[['udakashaanti/6/390','ತಚ್ಛಂ ಯೋರಾವೃಣೀಮಹೇ','Tachchham yor avrinimahe','The prayer for peace to all beings'],['shaantipanchakam','ಶಾಂತಿಪಂಚಕ','Shanti Panchakam','The five peace prayers'],['mantrapushpam','ಮಂತ್ರಪುಷ್ಪ','Mantrapushpam','Said with flowers in the hand'],['#ashirvadam','ಆಶೀರ್ವಾದ','Ashirvadam','The blessings, as the prasadam is given']]],
  ['Then the sattrumurai of the Prabandham',[['saattrumurai-vad','ಶಾತ್ತುಮುರೈ','Sattrumurai, Vadakalai','The last pasurams, vaazhi and mangalam'],['saattumurai','ಶಾತ್ತುಮುರೈ','Sattrumurai, Thenkalai','The last pasurams and vaazhi']]]]]};
/* the Vedic texts by kind: [name, what it holds, the texts in order]. A name with a * stands for every text that begins so; a text in no group is shown at the end */
const VEDIC=[['Pancha Suktam and Narayana Suktam','The five together on one page, then each by itself.','panchasuuktam purushasuuktam naaraayanasuuktam vishnusuuktam sriisuuktam bhuusuuktam niilaasuuktam'],
 ['Other suktams','For purity, food, good fortune, the stars and creation.','pavamaanasuuktam aghamarshanasuuktam_dp bhaagyasuuktam annasuuktam nakshatrasuuktam vishvakarmasuuktam naasadiiyasuuktam'],
 ['Upanishads','','taittiriiyopanishat mahaanaaraayanopanishat_dra naaraayanopanishat'],
 ['Shanti and blessing','Prayers for peace and well-being, and the mantras said with flowers.','shaantipanchakam ghoshashaanti udakashaanti svastivaachanam mantrapushpam'],
 ['Mantras for rites','Ekagnikandam has the mantras of the household rites, such as marriage; the Krimidhvamsana mantras are against worms.','ekaagnikaandam_* krimidhvamsanamantraa'],
 ['Taittiriya Aranyakam','Prashnas 1 to 5. The Taittiriya and Mahanarayana Upanishads come from its later prashnas.','aaranyakam_*'],
 ...['first','second','third'].map((n,i)=>['Taittiriya Brahmana '+(i+1),`The ${n} ashtaka, by prashna.`,`braahmanam_${i+1}_*`])];
const vedic=()=>{const all=LISTS.vedic.items,done=new Set,G=VEDIC.map(([n,t,l])=>[n,t,l.split(' ').flatMap(w=>w.endsWith('*')?all.filter(x=>typeof x==='string'&&x.startsWith(w.slice(0,-1))):all.filter(x=>x===w))]);
  for(const g of G)for(const x of g[2])done.add(x);const left=all.filter(x=>!done.has(x));if(left.length)G.push(['More Vedic texts','',left]);
  return `<div class="vers jump">${G.map((g,i)=>`<button class="pill" data-jump="v${i}">${esc(g[0])}</button>`).join('')}</div>`+G.map(([n,t,l],i)=>block(n,l).replace('<h2 class="grp">',`<h2 class="grp" id="v${i}">`).replace('</h2>','</h2>'+(t?`<p class="gnote">${esc(t)}</p>`:''))).join('')};
const setRow=([a,kn,en,what])=>`<li><a href="${a[0]==='#'?a:'read.html#'+a}"><b>${esc(kn)}</b><strong>${esc(en)}</strong><em>${esc(what)}</em></a></li>`;
const setView=k=>{const[n,kn,t,g]=SETS[k];return `<h2 class="grp">${esc(n)}<small>${esc(kn)}</small></h2><p class="gnote">${esc(t)}</p>${g.map(([h,l])=>`<h2 class="grp">${esc(h)}</h2><ul class="list one">${l.map(setRow).join('')}</ul>`).join('')}`};
const setCard=k=>setRow(['#'+k,SETS[k][1],SETS[k][0],SETS[k][3].map(g=>g[0]).join('; ')]);
/* recitations at a slow pace, in the Hanuman section: video, name, by whom, how long */
const RAS='Rasraj Ji Maharaj',ASH='Guruji Ashwinkumar Pathak',SLOW=[['N86zFLRGHVE','Hanuman Chalisa',RAS,'4 min'],['Yq5E2v_8D0Q','Hanuman Chalisa, 11 times',RAS,'47 min'],['qsR183MFOtA','Bajrang Baan',RAS,'4 min'],['wuYgr4gcNLw','Bajrang Baan, with the words',RAS,'4 min'],['mUbi7EK6fu4','Sankat Mochan Hanuman Ashtak, with the words',RAS,'4 min'],['noT912b6DVs','Hanuman Bahuk',RAS,'26 min'],['bzi735yAse4','Sundarkand path (his channel)',ASH,'1 h 43 min'],['-zkJa4tz3WU','Sundarkand path, unhurried',ASH,'1 h 50 min'],['3bBXbmvHteU','Sundarkand path with Chalisa and Aarti, with the words',ASH,'1 h 41 min']];
const slow=()=>`<h2 class="grp" id="slow">Videos at a slow pace<small>on YouTube</small></h2><ul class="list one">${SLOW.map(([v,n,w,t])=>`<li><a href="https://www.youtube.com/watch?v=${v}" target="_blank" rel="noopener"><strong>▶ ${esc(n)} ↗</strong><em>${esc(w)} · ${t}</em></a></li>`).join('')}</ul>`;
const TEMPLE='<li><a href="utsava.html#temple"><b>ದೇವಾಲಯ ಪೂಜಾ ಸಂಕಲ್ಪ</b><strong>Temple pooja sankalpam</strong><em>For a man and for a woman, with blanks to fill in</em></a></li>';
/* the views after "All texts": the stotras by category come right after the Sundara Kandam */
const VIEWS=[COLLECTIONS[0],['nitya','Nityanusandhanam'],['festivals','Festivals'],['tarpanam','Tarpanam'],['homam','Homam'],['upavita','Yajnopavita'],['stotras','Stotras'],['ashirvadam','Ashirvadam'],['vedasattru','Vedic sattrumurai'],['vedic','Vedic texts'],['ashtottaram','Ashtottarams'],...COLLECTIONS.slice(1)];
/* the categories with a view of their own */
const OWN={vedic:1,ashtottaram:1};
const cards=ks=>`<div class="cats">${ks.map(k=>`<a href="${OWN[k]?'#'+k:'#stotras/'+k}"><b>${esc(LISTS[k].name)}</b><span>${LISTS[k].items.length} ${LISTS[k].items.length===1?'text':'texts'}</span></a>`).join('')}</div>`;
const grid=()=>HEADS.map(([h,ks])=>`<h2 class="grp">${esc(h)}</h2>${cards(ks)}`).join('');
/* the ashtottarams by whom they are on, each with its stotrams and its lists of 108 names */
const ashto=()=>{const pdf=u=>u.startsWith('http');
  const pill=([id,kind,label])=>`<a class="pill${pdf(id)?' pdf':''}" href="${pdf(id)?esc(id)+'" target="_blank" rel="noopener':'read.html#'+WORKS[id].docs[0][0]}">${kind==='names'?(pdf(id)?'108 names':size(id)):'Stotram'+(pdf(id)?'':' · '+size(id))}${label?', '+esc(label):''}${pdf(id)?' (PDF ↗)':''}</a>`;
  return `<p class="gnote">A stotram is in verses. The 108 names are said one by one, each with namaha, for archana. Where no page is made yet, the PDF on prapatti.com opens.</p>`
   +ASHTO.map(([g,rows])=>`<h2 class="grp">${esc(g)}<small>${texts(rows.reduce((n,r)=>n+r[3].length,0))}</small></h2><ul class="list ash">${rows.map(([h,kn,en,t])=>`<li><div class="who"><b>${esc(h)} · ${esc(kn)}</b><strong>${esc(en)}</strong></div><div class="vers">${t.map(pill).join('')}</div></li>`).join('')}</ul>`).join('')};
/* the mangalams by whom they are on: the gods, then the acharyas */
const mang=()=>{const n=g=>g.reduce((a,x)=>a+x[1].length,0);
  return `<div class="vers jump">${MANG.map(([h,g],i)=>`<button class="pill" data-jump="mang${i}">${esc(h)} · ${n(g)}</button>`).join('')}</div>`
   +MANG.map(([h,g],i)=>`<h2 class="prt" id="mang${i}">${esc(h)}<small>${texts(n(g))}</small></h2>${g.map(([t,ids])=>block(t,ids).replace(/^<h2 (.*?)<\/h2>/,'<h3 $1</h3>')).join('')}`).join('')};
const upTo='<a class="pill up" href="#stotras">← All categories</a>';
/* the songs, under the Lord they are sung to */
const bhaj=()=>'<div class="vers jump"><a class="pill" href="videos.html">▶ My videos: your own list</a> <a class="pill" href="suggestions.html#bhajan">+ Suggest a bhajan</a></div>'+BHAJANS.map(([h,ids])=>block(h,ids)).join('');
/* "All texts" is one card for each collection: the lists themselves are a tap further */
const SAMLI='<li><a href="utsava.html#samidadhanam"><b>ಸಮಿದಾಧಾನ</b><strong>Samidadhanam</strong><em>The fire offering of a brahmachari, morning and evening</em></a></li>';
const BRAHMA='<li><a href="utsava.html#brahmayajna"><b>ಬ್ರಹ್ಮಯಜ್ಞ, ದೇವರ್ಷಿತರ್ಪಣ</b><strong>Brahma Yajna and daily tarpanam</strong><em>To the devas, rishis and ancestors, and the daily portion of the Veda</em></a></li>';
const PRACTICE='<li><a href="utsava.html#practice"><b>ಸಂಕಲ್ಪ</b><strong>Sankalpa</strong><em>All of them in one place, phrase by phrase, to print</em></a></li>';
const SVOWS='<li><a href="utsava.html#sandhya/sankalpam"><b>ಸಂಧ್ಯಾ ಸಂಕಲ್ಪ ಅಭ್ಯಾಸ</b><strong>Sandhya sankalpams, for practice</strong><em>Morning, midday and evening, each in full, to print</em></a></li>';
const SANDHYA='<li><a href="utsava.html#sandhya"><b>ಸಂಧ್ಯಾವಂದನ</b><strong>Sandhyavandanam</strong><em>Morning, midday and evening, with svaras</em></a></li><li><a href="utsava.html#sandhya/quick"><b>ಪ್ರಾಶನ, ಆವಾಹನ, ಉಪಸ್ಥಾನ</b><strong>Trikala mantras</strong><em>Sandhyavandanam: the mantras that differ morning, midday and evening</em></a></li>';
const RISHI='<li><a href="utsava.html#sandhya/rishi"><b>ಋಷಿ, ಛಂದಸ್, ದೇವತಾ</b><strong>Sandhyavandanam: rishi, chandas, devata</strong><em>Where to touch the head, the nose and the chest</em></a></li>';
const SPACE='<li><a href="space.html"><b>ನನ್ನ ದಾಖಲೆಗಳು</b><strong>My documents</strong><em>Your own files in a space on this device, also without internet</em></a></li>';
const HOMAM=[SAMLI,'<li><a href="utsava.html#homam"><b>ಹೋಮ</b><strong>Homam at home</strong><em>A short homam step by step, for the form of the Lord you choose</em></a></li>','<li><a href="utsava.html#darbha"><b>ದರ್ಭ ಪರಿಸ್ತರಣ</b><strong>Darbha placements for homams</strong><em>Where the tips point, what lies above and below, and when</em></a></li>','<li><a href="utsava.html#tarpanam/shraddham"><b>ಪ್ರತ್ಯಾಬ್ದಿಕ ಶ್ರಾದ್ಧ</b><strong>Yearly shraddham at home, with homa</strong><em>Sankalpam, homa, meal and pindas</em></a></li>'];
const UPAVITA=['<li><a href="utsava.html#pratishtha"><b>ಯಜ್ಞೋಪವೀತಪ್ರತಿಷ್ಠಾ</b><strong>Yajnopavita pratishtha</strong><em>Consecrating a new thread before it is worn</em></a></li>','<li><a href="utsava.html#dharana"><b>ಯಜ್ಞೋಪವೀತಧಾರಣ</b><strong>Putting on the yajnopavita</strong><em>Changing the thread on any day</em></a></li>','<li><a href="utsava.html#upakarma"><b>ಉಪಾಕರ್ಮ</b><strong>Avani Avittam</strong><em>The yearly rite, with the new thread and Gayatri Japam</em></a></li>'];
/* the start page: every collection and page once, under a heading. A collection not named here comes under "More" */
const SECTIONS=[['Every day',['nitya','=dinachari.html|The day at home|For each person, from waking to sleep, and why','=achara.html#today|Today\'s practice|What the day asks for, and what to avoid','=achara.html#rules|Daily rules|Tulasi, haircut, bath, ashaucha and more','=utsava.html#sandhya|Sandhyavandanam|Morning, midday and evening, with svaras','=utsava.html#aradhanam|Aradhanam|Puja at home, step by step','=utsava.html#brahmayajna|Brahma Yajna and daily tarpanam|To the devas, rishis and ancestors, and a part of the Veda','=utsava.html#samidadhanam|Samidadhanam|Morning and evening fire offering']],
 ['Ramayana and Hanuman',['sundara','=parayana.html#schedule|41-day parayana|All dates and sankalpam','ramayana','hanuman']],
 ['Divya Prabandham',['prabandham','=adhyayana.html#schedule|Adhyayana Utsavam|The 4,000 in 21 days','dhanur']],
 ['Stotras and Vedas',['stotras',`=#stotras/mangalam|Mangalam|${LISTS.mangalam.items.length} texts, on gods and acharyas`,`=#stotras/bhajans|Bhajans|${LISTS.bhajans.items.length} songs to sing, with videos`,'=videos.html|My videos|Paste your YouTube links and play them one after another','vedasattru','desika','ashtottaram','vedic','=achara.html#anadhyayana|When to recite|Adhyayana and anadhyayana']],
 ['Puranas and Gita',['ramayana','bhagavatam','gita','narayaneeyam']],
 ['Festivals and rites',['festivals','homam','upavita','=utsava.html#upakarma|Avani Avittam|New thread and Gayatri Japam','=achara.html#ekadashi|Ekadashi and Dvadashi|The next dates, the fast, and when to break it']],
 ['Tarpanam',['tarpanam','=utsava.html#tarpanam/mahalaya|Mahalaya|Every day of the fortnight, with its sankalpam','=utsava.html#tarpanam/shraddham|Yearly shraddham|At home, with homa','=utsava.html#grahana|Eclipses|The rules, and the next ones seen from your place']],
 ['General',['=learn.html|Learn|For children, the Alvars, and the parts of prayer','=utsava.html#practice|Sankalpa|All sankalpams in one place, phrase by phrase','=utsava.html#temple|Temple pooja sankalpam|For a man and a woman, with blanks','ashirvadam','=pravachanam.html|Pravachanam|Talks, summaries and written meanings, by group']],
 ['Your family',['=birthdays.html|Star birthdays|Dates and sankalpam','=sankalpam.html|Names for the sankalpam|Typed once, used on every page','=sankalpam.html#plan|My poojas|Mark the days on a calendar and follow them','=videos.html|My videos|Your own list of YouTube links, played one after another','=suggestions.html|Suggestions|Ask for a bhajan, a text or a video, and see the list','=space.html|My documents|Your own files, kept on this device','=settings.html|Settings|Place, family and display','=settings.html#share|Share with another device|Settings, names and birthdays']]];
const about=k=>SETS[k]?(k==='ashirvadam'?'Blessings after a puja':'From the four Vedas to the blessing'):k==='stotras'?`${HEADS.flatMap(h=>h[1]).length} categories`:k==='festivals'?`${FEST.length} with steps and sankalpam`:k==='tarpanam'?'Steps and sankalpam by day':k==='homam'?'Steps and darbha placements':k==='vedic'?`${LISTS.vedic.items.length} texts in ${VEDIC.length} categories`:k==='upavita'?'Pratishtha and putting it on':texts(k==='nitya'?NITYA.ten.length:OWN[k]?LISTS[k].items.length:COLLECTIONS.find(c=>c[0]===k)[2].length);
const overview=()=>{const left=VIEWS.map(v=>v[0]).filter(k=>!SECTIONS.some(x=>x[1].includes(k)));
  return [...SECTIONS,...(left.length?[['More',left]]:[])].map(([h,ks])=>`<h2 class="grp">${h}</h2><div class="cats">${ks.map(k=>k[0]==='='?dcard(...k.slice(1).split('|')):dcard('#'+k,VIEWS.find(v=>v[0]===k)[1],about(k))).join('')}</div>`).join('')};
/* Divya Prabandham: its start page, one thousand, one Aazhvaar, or the decads of one long work */
const PW=Object.keys(PRAB),THOUSANDS=[...new Set(PW.map(i=>WORKS[i].sec))];
/* each Aazhvaar in the traditional order, with the category of stotras on them */
const AZH=[['Poygai Aazhvaar','poigai-azhvar'],['Bhoothaththaazhvaar','bhutattazhvar'],['Peyaazhvaar','peyazhvar'],['Thirumazhisai Aazhvaar','tirumazhisai-azhvar'],['Nammaazhvaar','nammazhvar'],['Madhurakavi Aazhvaar','madhurakavi-azhvar'],['Kulasekhara Aazhvaar','kulasekhara-azhvar'],['Periyaazhvaar','periyazhvar'],['Aandaal','andal'],['Thondaradippodi Aazhvaar','tondaradippodi-azhvar'],['Thiruppaan Aazhvaar','tiruppan-azhvar'],['Thirumangai Aazhvaar','tirumangai-azhvar'],['Thiruvarangaththu Amudhanaar','ramanuja']];
const DMORE=['108divyadesapasurangal','desikaprabandhamindex'];
const by_=a=>PW.filter(i=>PRAB[i].by===a),nos=ids=>`${PRAB[ids[0]].nos[0]}–${PRAB[ids.at(-1)].nos[1]}`;
const texts=n=>`${n} ${n===1?'text':'texts'}`;
const dcard=(h,b,s)=>`<a href="${h}"><b>${esc(b).replace('Nityanus','Nityanu\u00ads').replace('Sandhyavan','Sandhya\u00advan')}</b><span>${esc(s)}</span></a>`;
/* every pasuram with the numbers its sources give it (pnos), made at the first search for a number */
let ALLNOS;
const allNos=()=>ALLNOS=ALLNOS||PW.flatMap(id=>{const o=[];for(let g=PRAB[id].nos[0];g<=PRAB[id].nos[1];g++)o.push({id,...pnos(id,g)});return o});
const purl=x=>{const d=PRAB[x.id].dec.filter(y=>y[5]<=x.g).at(-1);return `read.html#${verOf(x.id)}/${d?partOf(x.id,d):1}/${x.k}`};
/* "474", "1.2.1", "Thiruppaavai 24" or "prapatti 1.2.1" to the pasurams that carry the number, each with the source that gives it */
const byNumber=q=>{const m=/^(.*?)[\s,:#]*(\d+(?:[.\s-]\d+){0,2})$/.exec(q.trim());if(!m)return null;
  const n=m[2].split(/[.\s-]/).map(Number).join('.'),whole=/^\d+$/.test(n);
  const only=/prapatti/i.test(m[1])?'p':/acharya/i.test(m[1])?'a':/madurai/i.test(m[1])?'m':'';
  const name=fold(m[1].replace(/\b(prapatti|acharya)(\.com|\.org)?|\b(project )?madurai/ig,' ')).replace(/(^|\s)(pasuram|nalairam|divia|prabandam|verse|number|no\.?)(?=\s|$)/g,' ').split(/\s+/).filter(Boolean);
  const ids=PW.filter(id=>name.every(x=>words[id].includes(x)));if(!ids.length)return null;
  const rows=[],inside=[];
  for(const x of allNos()){if(!ids.includes(x.id))continue;const w=[];
    if(whole){const v=+n;if(!only&&x.g===v)w.push('4,000 count');if(only!=='p'&&only!=='a'){if(x.pm===v&&(x.pm!==x.g||only))w.push('Project Madurai');if(!only&&x.last===v&&x.last!==x.g&&x.last!==x.pm)w.push('count with Thiruvaaymozhi before the Nootrandhaadhi')}
      if(!only&&x.one===v&&x.one!==x.g&&(x.g===2713||x.g>2790))w.push('count with each madal as one')
      if(only!=='m'){const own=x.run||+x.k;if(own===v&&!(only==='a'&&(x.run||!x.ac))){const l=x.run?'running number in prapatti.com':'number in this work';if(name.length||only)w.push(l);else if(!w.length)inside.push(x)}}}
    else{if(only!=='p'&&only!=='m'&&x.k===n)w.push(x.pp===n&&!only?'acharya.org and prapatti.com':'acharya.org');else if(only!=='a'&&only!=='m'&&x.pp===n)w.push('prapatti.com')}
    if(w.length)rows.push({...x,why:w})}
  return {n,rows:rows.sort((a,b)=>b.why.includes('4,000 count')-a.why.includes('4,000 count')),inside}};
const nrows=(r,all=true)=>{const li=x=>{const w=WORKS[x.id];return `<li><a href="${purl(x)}"><b>${esc(w.h)} · ${esc(w.kn)}</b><strong>${esc(w.en)} ${x.k}</strong><em>${r.n} in: ${x.why.join(', ')}. ${x.why.includes('4,000 count')?'':`Pāsuram ${x.g} of the 4,000. `}${esc(PRAB[x.id].by)}</em></a></li>`};
  return (r.rows.length?`<h2 class="grp">Pāsurams numbered ${r.n}</h2><ul class="list">${r.rows.map(li).join('')}</ul>`:'')
   +(all&&r.inside.length?`<h2 class="grp">Number ${r.n} inside one work<small>${texts(r.inside.length)}</small></h2><div class="vers">${r.inside.map(x=>`<a class="pill" href="${purl(x)}">${esc(WORKS[x.id].en)} ${x.k}</a>`).join('')}</div>`:'')};
/* the version last chosen inside a text; else the first one, which has the word meanings where there are any */
const verOf=id=>{const ds=WORKS[id].docs.map(d=>d[0]),want=store.get('ct-prab','');return ds.find(d=>want&&d.endsWith(want))||ds[0]};
const partOf=(id,d)=>DOCS[verOf(id)].f==='tv'?PRAB[id].dec.indexOf(d)+1:d[4];
const prow=id=>{const w=WORKS[id],p=PRAB[id];return `<li><a href="read.html#${verOf(id)}"><b>${esc(w.h)} · ${esc(w.kn)}</b><strong>${esc(w.en)}</strong><em>${esc(w.what).replace(/\d+–\d+/,'<span class="nb">$&</span>')}</em></a>${p.dec.length?`<div class="vers"><a class="pill" href="#prabandham/${id}">${p.dec.length} thirumozhis ›</a></div>`:''}</li>`};
const NTH=['First','Second','Third','Fourth'];
const thousand=(s,i)=>{const ids=PW.filter(x=>WORKS[x].sec===s),[ta,k,e]=s.split(' · ');return `<section class="thou" id="th${i+1}"><h2><span>${NTH[i]} thousand · pāsurams ${nos(ids)}</span>${esc(k)} · ${esc(ta)}<small>${esc(e)} · ${texts(ids.length)}</small></h2><ul class="list">${ids.map(prow).join('')}</ul></section>`};
const TABS=[['','The 4,000'],['azhvaars','By Aazhvaar'],['related','Related texts']];
const tabs=k=>`<div class="vers tabs" role="group" aria-label="Divya Prabandham">${TABS.map(([t,l])=>`<a class="pill${t===k?' solid':''}"${t===k?' aria-current="true"':''} href="#prabandham${t?'/'+t:''}">${l}</a>`).join('')}</div>`;
const pStart=()=>tabs('')+`<form class="goto" id="goto"><label for="pn">Go to pāsuram</label><input id="pn" type="text" autocomplete="off" required placeholder="474 or 1.2.1"><button class="pill solid">Go</button></form><p class="gnote">The number in acharya.org, prapatti.com, Project Madurai or the 4,000. A name helps: Thiruppaavai 24.</p><div id="pnres" role="status"></div>
<div class="cats four">${THOUSANDS.map((s,i)=>{const ids=PW.filter(x=>WORKS[x].sec===s);return dcard(`#prabandham/${i+1}`,s.split(' · ')[1],`${NTH[i]} · ${nos(ids)}`)}).join('')}</div>${THOUSANDS.map(thousand).join('')}`;
/* the daily recitation, in order, for the Vadakalai or the Thenkalai; the one last chosen opens first */
/* Thiruppaavai, short, for the day of Margazhi (reader.js puts it together), in the version last chosen */
const margazhi=()=>{const f=FEST.find(x=>x.id==='dhanurmasa'),o=f&&UT.now(f,UT.today(P()),P());return o?Math.min(30,o[1]):0},shortTo=()=>'read.html#'+verOf('tiruppaavai').replace('tiruppaavai','tiruppaavai-short');
const SHORTLI=()=>{const n=margazhi();return `<li><a href="${shortTo()}${n?'/'+n:''}"><b>ತಿರುಪ್ಪಾವೈ · திருப்பாவை</b><strong>Thiruppaavai, short${n?`: day ${n}`:''}</strong><em>Verse of the day twice, with the ones before and after it, the first and the last two, then the verse of the day again, between Thiruppallaandu 1 and 2</em></a></li>`};
const KAL=[['vad','Vadakalai'],['ten','Thenkalai']];
// the version that has the taniyans: the pages with word meanings begin at the first pāsuram
const sung=id=>{const v=verOf(id);return v.includes('.')?v:(WORKS[id].docs.find(d=>d[0].includes('.'))||[v])[0]};
const nrow=([id,name,part,decs,url],i)=>{const n=i?i+'. ':'',w=WORKS[id];
  if(!w)return `<li><a href="${esc(url)}" target="_blank" rel="noopener"><strong>${n}${esc(name)}</strong><em>Not on this site yet: opens koyil.org ↗</em></a></li>`;
  const p=PRAB[id],v=p?sung(id):w.docs[0][0],dec=x=>p.dec.find(d=>d[0]===x);
  return `<li><${decs.length?'div class="who"':`a href="read.html#${v}${part?'/'+part:''}"`}><b>${esc(w.h)}${w.kn&&w.kn!==w.h?' · '+esc(w.kn):''}</b><strong>${n}${esc(name||w.en)}</strong><em>${esc(decs.length?`${decs.length} ${decs.length===1?'thirumozhi':'thirumozhis'}, in order`:w.what)}</em></${decs.length?'div':'a'}>${decs.length?`<div class="vers">${decs.map(x=>`<a class="pill" href="read.html#${v}/${partOf(id,dec(x))}/d${x}">${x} ${esc(dec(x)[3])}</a>`).join('')}</div>`:''}</li>`};
const nitya=k=>{k=NITYA[k]&&k!=='plus'?k:store.get('ct-kalai','vad');store.set('ct-kalai',k);
  return `<div class="vers tabs" role="group" aria-label="Nityanusandhanam">${KAL.map(([t,l])=>`<a class="pill${t===k?' solid':''}"${t===k?' aria-current="true"':''} href="#nitya/${t}">${l}</a>`).join('')}</div><h2 class="grp">Nityanusandhanam, ${KAL.find(x=>x[0]===k)[1]}<small>daily recitation, in order</small></h2><ul class="list one"><li><a href="utsava.html#aradhanam"><b>ಭಗವದಾರಾಧನ</b><strong>Aradhanam at home</strong><em>The daily worship step by step, with a short form</em></a></li><li><a href="aradanam-pers.html"><b>ಭಗವದಾರಾಧನಂ</b><strong>Aradhanam, personal copy</strong><em>The order followed in one home</em></a></li><li><a href="aradanam-pers-short.html"><b>ಭಗವದಾರಾಧನಂ</b><strong>Aradhanam, short version</strong><em>The personal copy, for days when time is short</em></a></li>${SHORTLI()}${SAMLI}</ul><p class="gnote">Say the taniyans of each work before it; they stand at the top of its page (for Periyaazhvaar Thirumozhi and Thiruvaaymozhi, at the top of Paththu 1). Pages with word meanings are under Version, where a work has them. The set and its order differ from place to place: follow your acharya and elders. In the anadhyayana days the Divya Prabandham is not recited.</p><ul class="list one">${NITYA[k].map((r,i)=>nrow(r,i+1)).join('')}</ul>`
   +(k==='ten'?`<h2 class="grp">Added in some books</h2><ul class="list one">${NITYA.plus.map(r=>nrow(r,0)).join('')}</ul><p class="gnote">Also Jnaana Saaram, Prameya Saaram, Saptha Kaadhai and Iyal Saaththu, which are not on this site yet.</p><p class="gnote">Order: <a href="https://divyaprabandham.koyil.org/index.php/2020/06/nithyanusandhanam/" target="_blank" rel="noopener">koyil.org</a>. Additions: the Thenkalai book of T.C.A. Venkatesan.</p>`:`<p class="gnote">Order: the Vadakalai book of T.C.A. Venkatesan, which also has pāsurams for the Lord's bath (Thirumanjana Paasurangal) after Neeraattam. The thirumozhis of Koyil Thiruvaaymozhi are those listed by <a href="https://divyaprabandham.koyil.org/index.php/2020/05/koyil-thiruvaimozhi-simple/" target="_blank" rel="noopener">koyil.org</a>.</p>`)};
const pAzh=()=>tabs('azhvaars')+`<h2 class="grp">By Aazhvaar</h2><div class="cats">${AZH.map(([a,l])=>{const ids=by_(a);return dcard(`#prabandham/${l}`,a,`${texts(ids.length)} · ${ids.reduce((n,i)=>n+PRAB[i].nos[1]-PRAB[i].nos[0]+1,0).toLocaleString('en')} ${ids.length===1&&PRAB[ids[0]].nos[0]===PRAB[ids[0]].nos[1]?'pāsuram':'pāsurams'}`)}).join('')}</div>`;
const pMore=()=>tabs('related')+block('Taniyans',['divya-prabandham-arambham','podu-taniyangal','naalaayirattaniyangal-vad'])+block('Closing verses',['saattumurai'])+`<h2 class="grp">Collections</h2><div class="cats">${DMORE.map(k=>dcard('#stotras/'+k,k[0]==='1'?'Pāsurams on the 108 Divya Desams':'Desika Prabandham',texts(LISTS[k].items.filter(x=>typeof x==='string').length))).join('')}</div>`;
const pWork=id=>{const w=WORKS[id],p=PRAB[id],v=verOf(id),groups=new Map();p.dec.forEach(d=>groups.set(d[4],[...(groups.get(d[4])||[]),d]));
  return `<h2 class="grp">${esc(w.h)} · ${esc(w.kn)}<small>${esc(w.en)} · ${esc(w.what)}</small></h2>`
  +[...groups].map(([n,ds])=>`${groups.size>1?`<h3 class="pth">Paththu ${n}</h3>`:''}<div class="cats decs">${ds.map(d=>`<a href="read.html#${v}/${partOf(id,d)}/d${d[0]}"><b>${d[0]} · ${esc(d[1])}</b><span>${esc(d[3])}</span></a>`).join('')}</div>`).join('')};
const pBack='<a class="pill up" href="#prabandham">← Divya Prabandham</a>';
const VIEW={azhvaars:pAzh,related:pMore};
const pView=k=>{const a=AZH.find(x=>x[1]===k);
  if(VIEW[k])return VIEW[k]();
  if(a){const on=LISTS[k].items.filter(i=>typeof i==='string'&&!PRAB[i]);return '<a class="pill up" href="#prabandham/azhvaars">← All Aazhvaars</a>'+`<h2 class="grp">${esc(a[0])}<small>${texts(by_(a[0]).length)}</small></h2><ul class="list">${by_(a[0]).map(prow).join('')}</ul>`+(on.length?block(k==='ramanuja'?'Stotras on or by Raamaanuja':`Stotras on or by ${a[0]}`,on):'')}
  if(PRAB[k]&&PRAB[k].dec.length)return pBack+pWork(k);
  return pStart()};
let cat='';
let coll='all';
$('colls').innerHTML=[['all','← Main page'],...VIEWS].map(([k,l])=>`<button class="pill" data-c="${k}">${esc(l)}</button>`).join('');
/* "19.5", "sarga 19" or "19 5" goes straight to the Sundara Kandam */
const direct=q=>{const m=/^(?:sundara\S*\s*)?(?:sarga\s*)?(\d+)(?:[\s.:,/]+(\d+))?$/i.exec(q);if(!m)return'';const p=DOCS.sundarakandam.parts[m[1]-1];if(!p||(m[2]&&(+m[2]<1||+m[2]>p[1])))return'';
  return `<ul class="list"><li><a href="read.html#sundarakandam/${+m[1]}${m[2]?'/'+ +m[2]:''}"><b>सुन्दरकाण्डम् · ಸುಂದರಕಾಂಡಮ್</b><strong>Sundara Kandam, Sarga ${+m[1]}${m[2]?', verse '+ +m[2]:''}</strong><em>${p[1]} verses in this sarga</em></a></li></ul>`};
/* festivals and tarpana days, the next one first, for the place chosen (utsava.js) */
const P=()=>UT.place();
const placeBox=()=>`<p class="gnote"><label>Dates for <select id="place">${UT.options()}</select></label> <a href="settings.html">Settings</a></p>`;
const until=(D,now)=>{const n=Math.round((Date.UTC(D.y,D.m-1,D.d)-Date.UTC(now.y,now.m-1,now.d))/864e5);return n?n===1?'tomorrow':n<60?`in ${n} days`:'':'today'};
const when=(D,now)=>{const u=until(D,now);return `<strong>${UT.show(D,{weekday:'short',month:'short',day:'numeric',...(D.y===now.y?{}:{year:'numeric'})})}${u?` · ${u}`:''}</strong>`};
const utsava=()=>{const now=UT.today(P()),L=FEST.map(f=>[UT.dates(f.rule,now,P())[0],f]),on=FEST.map(f=>[UT.now(f,now,P()),f]).filter(x=>x[0]);
  const row=([D,f])=>`<li><a href="utsava.html#${f.id}"><b>${esc(f.name)}</b>${D?when(D,now):'<strong>Through the year</strong>'}<em>${esc(f.kn)}</em></a></li>`;
  return `<h2 class="grp">Festivals<small>the next one first</small></h2><p class="gnote">For each: how to prepare, the steps, the sankalpam for its day, verses to say, texts to chant and what to offer. Vadakalai form.</p>${placeBox()}<ul class="list one">${on.map(([[,n],f])=>`<li><a href="utsava.html#${f.id}"><b>${esc(f.name)}</b><strong>Now, day ${n}</strong><em>${esc(f.kn)}</em></a></li>`).join('')}${L.filter(x=>x[0]&&!on.some(y=>y[1]===x[1])).sort((a,b)=>a[0].t0-b[0].t0).concat(L.filter(x=>!x[0])).map(row).join('')}</ul><p class="gnote">Days are found by the ${UT.A.called} reckoning. Confirm them with your almanac.</p>`};
const tarpana=()=>{const now=UT.today(P()),all=UT.tarpDays(['darsha','sankramana','mahalaya','ashtaka','anvashtaka'],now,P()).filter(x=>x[0].t0<now.t0+366*864e5),M=all.filter(x=>x[1]==='mahalaya'),own=store.get('ct-pitru',{});
  // of the fortnight of Mahalaya the list has its first day and the days chosen most; its page has all
  const L=all.filter(x=>x[1]!=='mahalaya'||x===M[0]||/Maha|Madhya|Gaja|amav/.test(x[2].slice(10))).map(x=>x===M[0]?[x[0],x[1],'Mahalaya fortnight begins']:x);
  const mine=[];
  // the yearly shraddhams whose month and tithi were chosen on this device
  for(const[w,l]of[['yf','father'],['ym','mother']])if(UT.yearly(own,w).rule&&!(w==='ym'&&own.ma)){const d=UT.dates(UT.yearly(own,w).rule,now,P()),D=d.filter(x=>x.t0-d[0].t0<32*864e5).at(-1);if(D){L.push([D,'shraddham','Yearly shraddham, '+l]);mine.push(l[0].toUpperCase()+l.slice(1)+': '+UT.show(D,{month:'short',day:'numeric',year:'numeric'}))}}
  L.sort((a,b)=>a[0].t0-b[0].t0);
  const span=M.length?`${UT.show(M[0][0],{month:'short',day:'numeric'})} to ${UT.show(M.at(-1)[0],{month:'short',day:'numeric',year:'numeric'})}`:'';
  return `<h2 class="grp">Darsha shraddham and tarpanam<small>Vadakalai form, Yajur Veda</small></h2><p class="gnote">The whole rite in order, with the sankalpam for the day, names filled in if you wish, and the mantras. For those whose father has passed away.</p><ul class="list one"><li><a href="utsava.html#tarpanam/mahalaya"><b>Mahalaya</b><strong>${span}</strong><em>Every day of the fortnight, with its sankalpam</em></a></li><li><a href="utsava.html#tarpanam/shraddham"><b>Yearly shraddham at home, with homa</b><strong>${mine.join(' · ')||'Finds your day from the month and tithi'}</strong><em>Sankalpam, homa, meal and pindas</em></a></li></ul><div class="vers tarp">${UT.TARP.map(t=>`<a class="pill" href="utsava.html#tarpanam/${t[0]}">${esc(t[1].split(/,| \(/)[0])}</a>`).join('')}</div><h2 class="grp">The days of the coming year</h2>${placeBox()}<ul class="list one">${L.map(([D,id,n])=>`<li><a href="utsava.html#tarpanam/${id}/${D.y}-${String(D.m).padStart(2,'0')}-${String(D.d).padStart(2,'0')}"><b>${esc(n)}</b>${when(D,now)}</a></li>`).join('')}</ul><p class="gnote"><a href="utsava.html#grahana">Eclipses</a>, Yugadi, Manvadi, Vyatipata, Vaidhriti and the day after a yearly shraddham are in the buttons above. Days are found by the ${UT.A.called} reckoning. Confirm them with your purohita.</p>`};
/* the pages used most on this device (back.js counts them); the versions of one text are one entry, which opens the version used most */
const USED=6,byDoc={};Object.entries(WORKS).forEach(([id,w])=>w.docs.forEach(d=>byDoc[d[0]]=id));
const PAGE={'parayana.html':'41-day parayana: dates and sankalpam','adhyayana.html':'Adhyayana Utsavam','sankalpam.html':'Names for the sankalpam','birthdays.html':'Star birthdays','videos.html':'My videos','suggestions.html':'Suggestions: a new bhajan, text or video','pravachanam.html':'Pravachanam','aradanam-pers.html':'Aradhanam, personal copy','aradanam-pers-short.html':'Aradhanam, short version'};
const used=()=>{const now=Date.now(),by={};
  for(const[k,v]of Object.entries(store.get('ct-used',{}))){if(!Array.isArray(v))continue;const s=v[0]*.5**((now-v[1])/2592e6),[f,h='']=k.split('#'),day=parayana();let e;
    if(f==='read.html'){const w=byDoc[h];e=h==='parayana-day'?day&&[k,'41-day parayana: today',k+'/'+day.n]:/^tiruppaavai-short/.test(h)?['tiruppaavai-short','Thiruppaavai, short',k]:w&&[w,WORKS[w].en,k]}
    else if(f==='utsava.html')e=h&&[k,FEST.find(x=>x.id===h)?.name||v[2],k];
    else e=PAGE[f]&&[f,PAGE[f],f];
    if(!e)continue;const o=by[e[0]]??={s:0,top:0,keys:[]};o.s+=s;o.keys.push(k);if(s>o.top)Object.assign(o,{top:s,name:e[1],href:e[2]})}
  return Object.values(by).sort((a,b)=>b.s-a.s).slice(0,USED)};
/* beside them, in a tab of their own, the favourites: what was marked with ☆ in a text, or with the ☆ here. The tab opened last is kept */
const fav=x=>{const k=x.href.startsWith('read.html#')?x.href.slice(10).replace(/^(parayana-day)\/.*/,'$1'):x.href.includes('#')?x.href:x.href+'#';return[k,x.name,/^(parayana-day|tiruppaavai-short)/.test(k)?'Page of today':/\.html#/.test(k)?'Page':'Whole text']};
let allFav=false;
const drawUsed=()=>{const l=used(),m=marks(),on=new Set(m.map(x=>x[0])),tab=store.get('ct-utab','used')==='fav'?'fav':'used',f=allFav?m:m.slice(0,12);
  $('used').innerHTML=l.length||m.length?`<div class="utabs" role="group" aria-label="Your lists">${[['used','Frequently used'],['fav',`★ Favourites${m.length?` (${m.length})`:''}`]].map(([k,n])=>`<button data-utab="${k}" aria-pressed="${k===tab}">${n}</button>`).join('')}</div>`+(tab==='used'
    ?l.length?`<ul>${l.map((x,i)=>{const y=on.has(fav(x)[0]);return `<li><a href="${esc(x.href)}">${esc(x.name)}</a><button data-fav="${i}" aria-pressed="${y}" aria-label="Favourite: ${esc(x.name)}">${y?'★':'☆'}</button><button data-unuse="${esc(x.keys.join(' '))}" aria-label="Remove from frequently used: ${esc(x.name)}">✕</button></li>`}).join('')}</ul>`:'<p>Nothing yet. The pages you open most will be listed here.</p>'
    :m.length?`<ul>${f.map(([h,n,at])=>`<li><a href="${esc(/\.html#/.test(h)?h:'read.html#'+h)}">${esc(n)}${at?`<small>${esc(at)}</small>`:''}</a><button data-unfav="${esc(h)}" aria-label="Remove from favourites: ${esc(n+', '+at)}">✕</button></li>`).join('')}</ul>${f.length<m.length?`<button class="pill" data-allfav>Show all ${m.length}</button>`:''}`
    :'<p>No favourites yet. Tap ☆ beside a name under Frequently used, or ☆ beside a verse in any text. ★ at the top of a text keeps the whole text.</p>'):''};
$('used').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;let next='';
  if(d.utab){store.set('ct-utab',d.utab);next=`[data-utab=${d.utab}]`}
  else if('allfav'in d){allFav=true;next='[data-utab=fav]'}
  else if(d.fav){const x=fav(used()[d.fav]);marks().some(m=>m[0]===x[0])?unmark(x[0]):store.set('ct-marks',[x,...marks()]);next=`[data-fav="${d.fav}"]`}
  else if(d.unfav){unmark(d.unfav);next='[data-utab=fav]'}
  else if(d.unuse){const o=store.get('ct-used',{});for(const k of d.unuse.split(' '))delete o[k];store.set('ct-used',o);next='[data-utab=used]'}
  drawUsed();$('used').querySelector(next)?.focus()});
const draw=()=>{
  drawUsed();
  const q=$('q').value.trim();document.body.classList.toggle('home1',coll==='all');document.body.classList.toggle('inside',coll!=='all'||!!q);
  document.querySelectorAll('#colls button').forEach(b=>{const on=!q&&b.dataset.c===coll;b.setAttribute('aria-pressed',String(on));if(on){const c=$('colls');c.scrollLeft=b.offsetLeft-c.offsetLeft-(c.clientWidth-b.offsetWidth)/2}});
  if(q){const f=fold(q).split(/\s+/),rank=id=>{const n=fold(WORKS[id].en);return n.startsWith(f[0])?2:n.includes(f[0])?1:0},hit=Object.keys(WORKS).filter(id=>f.every(x=>words[id].includes(x))||words[id].includes(q)).sort((a,b)=>rank(b)-rank(a));
    const nr=byNumber(q),d=direct(q)+(nr?nrows(nr):''),lists=Object.keys(LISTS).filter(k=>f.every(x=>fold(LISTS[k].name).includes(x)));const fe=FEST.filter(x=>f.every(y=>fold(x.name+' '+x.kn+' festival').includes(y))),tk=UT.TARP.filter(t=>f.every(y=>fold(t[1]+' '+t[2]+' tarpanam darsha shraddham pratyabdika'+(t[0]==='mahalaya'?' pitru paksha':'')).split(/[^\p{L}\p{M}]+/u).some(z=>z.startsWith(y)))),tp=tk.length>0,sm=['Samidadhanam samidhadhanam samitadhanam ಸಮಿದಾಧಾನ brahmachari agni karyam homam','Homam homa havan ಹೋಮ at home kunda','Darbha dharba darba kusha ದರ್ಭ paristaranam placement homam'].map((t,i)=>f.every(y=>fold(t).includes(y))?HOMAM[i]:'').join('')+(f.every(y=>fold('Brahma Yajna brahmayajna brahmayagnam brahma yajnam daily tarpanam devarshi deva rishi kandarshi pitru ಬ್ರಹ್ಮಯಜ್ಞ ದೇವರ್ಷಿತರ್ಪಣ').includes(y))?BRAHMA:'')+['Yajnopavita yagnopavita yajnopaveetham yagnopaveetham poonal punal janivara sacred thread prathishta pratishtha prathistana pratishthapana ಯಜ್ಞೋಪವೀತ ಪ್ರತಿಷ್ಠಾ','Yajnopavita yagnopavita yajnopaveetham yagnopaveetham poonal punal janivara sacred thread dharana dharanam ಯಜ್ಞೋಪವೀತ ಧಾರಣ'].map((t,i)=>f.every(y=>fold(t).includes(y))?UPAVITA[i]:'').join('');const own=[['sandhyavandanam sandhyavandana sandhya sandya vandanam vandana gayatri gayathri muktavidruma mukta vidruma dhyanam ಮುಕ್ತಾವಿದ್ರುಮ japam arghyam madhyahnikam madhyanikam prasanam upasthanam avahanam quick reference trikala mantras difference ತ್ರಿಕಾಲ ಸಂಧ್ಯಾವಂದನ ಗಾಯತ್ರೀ',SANDHYA],['sankalpam sankalpa sankalp mantra mantras practice practise learn list all ಸಂಕಲ್ಪ ಅಭ್ಯಾಸ',PRACTICE],['sandhya sandya sandhyavandanam sankalpam sankalpams sankalpa sankalp practice practise learn list ಸಂಧ್ಯಾ ಸಂಕಲ್ಪ ಅಭ್ಯಾಸ',SVOWS],['sandhya sandhyavandanam rishi rushi chandas chhandas devata viniyoga touch head nose chest ಋಷಿ ಛಂದಸ್ ದೇವತಾ',RISHI],...['ashirvadam asirvadam aashirvadam ashirvachanam blessing ಆಶೀರ್ವಾದ','vedic veda sattrumurai satrumurai sattumurai saatrumurai shatrumurai shattumurai saattumurai ವೇದ ಶಾತ್ತುಮುರೈ'].map((t,i)=>[t,setCard(Object.keys(SETS)[i])]),['temple pooja puja archana kovil koil devalaya sankalpam sankalpa male female man woman ದೇವಾಲಯ ಪೂಜಾ ಸಂಕಲ್ಪ',TEMPLE],['my documents document personal space folder files offline own upload ನನ್ನ ದಾಖಲೆಗಳು',SPACE]].filter(x=>f.every(y=>fold(x[0]).split(' ').some(z=>z.startsWith(y)))).map(x=>x[1]).join('');$('out').innerHTML=(own?`<ul class="list one">${own}</ul>`:'')+d+(f.length&&f.every(y=>fold('Adhyayana Utsavam adhyayanotsavam 21 days schedule pagal pathu ra pathu ಅಧ್ಯಯನ').includes(y))?adhCard():'')+(fe.length||tp||sm?`<h2 class="grp">Festivals and tarpanam</h2><ul class="list">${sm}${fe.map(x=>`<li><a href="utsava.html#${x.id}"><b>${esc(x.kn)}</b><strong>${esc(x.name)}</strong><em>Steps, sankalpam and texts</em></a></li>`).join('')}${tk.length>4||tk.length===0?(tp?'<li><a href="#tarpanam"><b>ತರ್ಪಣ</b><strong>Darsha shraddham and tarpanam</strong><em>Steps, and the sankalpam by day</em></a></li>':''):tk.map(t=>`<li><a href="utsava.html#tarpanam/${t[0]}"><b>${esc(t[2])}</b><strong>${esc(t[1])}</strong><em>Steps, and the sankalpam by day</em></a></li>`).join('')}</ul>`:'')+(/(^| )(sankal|paraia|ಸಂಕಲ್|ಪಾರಾಯ)/.test(f.join(' '))?sankalpam():'')+(lists.length?`<h2 class="grp">Categories</h2>${cards(lists)}`:'')+block('Results',hit)||`<p class="foot">No text matches “${esc(q)}”. Try part of a name, a sarga number such as 19.5, or a pāsuram number such as 1.2.1.</p>`;return}
  if(coll==='all')$('out').innerHTML=overview()
  else if(coll==='stotras')$('out').innerHTML=cat==='mangalam'?upTo+mang():cat==='bhajans'?bhaj():cat?upTo+block(LISTS[cat].name,LISTS[cat].items)+(cat==='hanuman'?slow():''):grid();
  else if(SETS[coll])$('out').innerHTML=setView(coll);
  else if(coll==='vedic')$('out').innerHTML=vedic();
  else if(coll==='nitya')$('out').innerHTML=nitya(cat);
  else if(coll==='festivals')$('out').innerHTML=utsava();
  else if(coll==='tarpanam')$('out').innerHTML=tarpana();
  else if(coll==='upavita')$('out').innerHTML=`<h2 class="grp">Yajnopavita<small>pratishtha, and putting it on</small></h2><ul class="list one">${UPAVITA.join('')}</ul>`;
  else if(coll==='homam')$('out').innerHTML=`<h2 class="grp">Homam<small>steps, sankalpam and darbha</small></h2><ul class="list one">${HOMAM.join('')}</ul>`;
  else if(coll==='ashtottaram')$('out').innerHTML=ashto();
  else if(coll==='prabandham')$('out').innerHTML=(cat?'':adhCard())+pView(cat);
  else{const c=COLLECTIONS.find(x=>x[0]===coll);$('out').innerHTML=(coll==='sundara'?sankalpam():coll==='hanuman'?'<div class="vers jump"><button class="pill" data-jump="slow">▶ Videos at a slow pace</button></div>':'')+block(c[1],c[2],true)+(coll==='hanuman'?slow():'')}
};
const pick=k=>{let [a,b='']=k.split('/');if(a==='stotras'&&OWN[b])[a,b]=[b,''];if(a==='prabandham'&&b==='daily')[a,b]=['nitya',''];coll=VIEWS.some(c=>c[0]===a)?a:'all';cat=coll==='prabandham'||coll==='nitya'||(coll==='stotras'&&LISTS[b])?b:'';draw()};
const to=k=>{$('q').value='';if(location.hash.slice(1)===k)pick(k);else location.hash=k};
$('colls').addEventListener('click',e=>{const b=e.target.closest('button');if(b)to(b.dataset.c)});
$('q').addEventListener('input',draw);
$('out').addEventListener('change',e=>{if(e.target.id==='place'){store.set('ct-place',e.target.value);draw();$('place').focus()}});
$('out').addEventListener('click',e=>{const b=e.target.closest('[data-jump]');if(b)$(b.dataset.jump).scrollIntoView()});
/* coming back from the reader, show the favourites as they are now */
addEventListener('pageshow',e=>{if(e.persisted){Object.assign(prefs,store.get('ct-prefs',{}));draw();letters()}});
$('out').addEventListener('submit',e=>{e.preventDefault();const r=byNumber($('pn').value);
  if(r&&r.rows.length===1)location.href=purl(r.rows[0]);
  else $('pnres').innerHTML=r&&nrows(r)||`<p>No pāsuram has the number “${esc($('pn').value)}”.</p>`});
/* a card of one thousand goes down to its section, also when tapped a second time */
const toThousand=()=>{const t=coll==='prabandham'&&$('th'+cat);if(t)t.scrollIntoView();return !!t};
$('out').addEventListener('click',e=>{const a=e.target.closest('.four a');if(a&&a.getAttribute('href')===location.hash){e.preventDefault();toThousand()}});
addEventListener('hashchange',()=>{$('q').value='';pick(location.hash.slice(1));if(toThousand());else if(cat)$('colls').scrollIntoView();else if(scrollY>$('colls').offsetTop)$('colls').scrollIntoView()});
/* Today: the last place read, today's part of the 41 days and of the Adhyayana Utsavam, the next festival, star birthdays of the week */
const last=store.get('ct-last',null);let day=parayana();
const tcard=(href,top,b,at='',d='')=>`<a href="${href}"><span>${top}</span><b>${b}</b>${at?`<span>${at}</span>`:''}${d?`<span class="d">${d}</span>`:''}</a>`;
const festCard=()=>{const now=UT.today(P()),on=FEST.map(f=>[UT.now(f,now,P()),f]).find(x=>x[0]);
  const n=FEST.map(f=>[UT.dates(f.rule,now,P())[0],f]).filter(x=>x[0]&&!(on&&x[1]===on[1])).sort((a,b)=>a[0].t0-b[0].t0)[0];
  return (on?tcard('utsava.html#'+on[1].id,'Festival, now',esc(on[1].name),`Day ${on[0][1]}`):'')+(n?tcard('utsava.html#'+n[1].id,'Next festival',esc(n[1].name.replace(/^Every /,'')),[UT.show(n[0],{weekday:'short',month:'short',day:'numeric'}),until(n[0],now)].filter(Boolean).join(' · ')):'')};
const dueCard=()=>{const L=UT.poojasDue(),x=L[0];return x?tcard('sankalpam.html#p-'+x[2].id,'My pooja',esc(UT.poojaName(x[2])+(UT.planPart(x[2],x[1])?': '+UT.planPart(x[2],x[1])[0]:'')),(x[0]===0?'today':x[0]===1?'tomorrow':`in ${x[0]} days`)+(L.length>1?` · ${L.length-1} more this week`:'')):''};
const soonest=()=>UT.BDAY().flatMap(b=>{try{const x=UT.nextBday(b)[0];return x&&x.days<=7?[[x,b]]:[]}catch{return[]}}).sort((a,b)=>a[0].days-b[0].days);
/* the place for the day, the tithi and the sunrise: by the clock of the device until one is chosen; the choice stays until it is changed here or in Settings */
const placeRow=()=>{const p=P(),o=x=>new Intl.DateTimeFormat('en-US',{timeZone:p.tz,...x}).format(new Date());
  return `<div class="wh"><h2>Today</h2><label><span class="sr">Place and time zone</span><select id="wh"><option value="ask">${store.get('ct-here',null)?'Find my current location again…':'Use my current location…'}</option><option value="city">Type a city…</option>${UT.options()}</select></label><p><time>${o({weekday:'long',month:'long',day:'numeric'})}, ${o({hour:'numeric',minute:'2-digit',timeZoneName:'short'})}</time> · <a href="settings.html">More in Settings</a></p><p id="whm" role="status"></p></div>`};
/* the panchangam of the day at that place; whether the rest is open is kept */
const LET=[['kn','ಕನ್ನಡ'],['sa','संस्कृतम्'],['en','English']];
/* the sankalpam of the day, up to the words for what is done. Its row stands under the panchangam, open at first on a wide page */
const sank=()=>{const D=UT.today(P());return `<details class="snk" id="snk"${store.get('ct-snk',innerWidth>=900?1:0)?' open':''}><summary>Sankalpam for today</summary><div class="let" role="group" aria-label="Letters">${LET.map(([k,l])=>`<button data-let="${k}">${l}</button>`).join('')}</div><div id="snkt">${UT.kala(SANK.kala)}<p>${UT.words(D,D.up,D.down,'<span class="cue">then your rite, ending with karishye</span>')}</p></div><p class="src"><a href="utsava.html#practice">All sankalpams, and other days</a> · <a href="sankalpam.html">Add names</a></p></details>`};
const KNL=new WeakMap(),letters=()=>{CUT.undo();const s=store.get('sk41.script','kn'),f={sa:SANK.deva,en:SANK.roman}[s]||(t=>t),roots=[$('snkt'),$('tmt')].filter(Boolean);
  for(const r of roots){const w=document.createTreeWalker(r,NodeFilter.SHOW_TEXT);while(w.nextNode()){const x=w.currentNode;if(x.parentElement.closest('.typed'))continue;if(!KNL.has(x))KNL.set(x,x.data);const k=KNL.get(x);x.data=f(CUT.at(x.parentElement)?CUT.say(k):k,!x.nextSibling)}r.lang={sa:'sa',en:'sa-Latn'}[s]||'sa-Knda'}CUT.paint();
  for(const b of document.querySelectorAll('[data-let]'))b.setAttribute('aria-pressed',String(b.dataset.let===s));PAN.put(s);
  for(const b of document.querySelectorAll('[data-lng]'))b.setAttribute('aria-pressed',String(b.dataset.lng===LANGUAGE.now()))};
/* one language for the whole site: the choice at the top and the one at the sankalpam are the same */
const speak=s=>{Object.assign(prefs,LANGUAGE.set(s));letters()};
$('lng').addEventListener('click',e=>{const b=e.target.closest('[data-lng]');if(b)speak(b.dataset.lng)});
/* what the day asks for and what to avoid (UT.practice), as two rows of the panchangam. They are there every day */
const doDont=(p,second)=>{const L=UT.practice(UT.today(p),p),g=k=>L.find(x=>x[0]===k),why=x=>` (${esc(x[1].replace(/^.*?: |\.$/g,''))})`,yes=[],no=[],tu=g('Tulasi'),hc=g('Haircut');
  for(const x of L)if(!/^(Tulasi|Haircut|Veda|Divya Prabandham)$/.test(x[0]))yes.push(`<strong>${x[0]}.</strong> ${esc(x[1])}`);
  tu[2]?no.push('<strong>Plucking tulasi</strong>'+why(tu)):yes.push('<strong>Tulasi</strong> may be plucked, in the morning after sunrise.');
  hc[2]?no.push('<strong>Haircut</strong>'+why(hc)):yes.push(/^A good/.test(hc[1])?'<strong>Haircut</strong>: a good day for it.':'<strong>Haircut</strong> is allowed; Monday and Wednesday are better.');
  const row=(k,A)=>A.length?`<div><dt>${k}</dt><dd><ul>${A.map(x=>`<li>${x}</li>`).join('')}</ul></dd></div>`:'';
  const FD=UT.food(UT.today(p),p),from=[...new Map(FD.flatMap(x=>x[2]).map(x=>[x[0],x])).values()].map(([n,u])=>`<a href="${u}"${/^http/.test(u)?' target="_blank" rel="noopener"':''}>${esc(n)}</a>`).join(' · ');
  return `<dl class="dd">${row('Do',yes)}${row('Avoid',no)}<div><dt>Food</dt><dd><ul>${FD.map(([k,t])=>`<li><strong>${esc(k)}.</strong> ${esc(t)}</li>`).join('')}</ul><p class="src">Source: ${from} · <a href="achara.html#food">All the days</a></p></dd></div>${UT.study(UT.today(p),p).map(([k,ok,t])=>`<div><dt>${k}</dt><dd>${esc(t).replace(/^[^.:]+/,m=>`<strong>${m}</strong>`)}</dd></div>`).join('')}</dl>`+(second?'':`<details class="tm"${tu[2]?'':' open'}><summary>Mantra for plucking tulasi</summary><p id="tmt">ತುಲಸ್ಯಮೃತಜನ್ಮಾಸಿ ಸದಾ ತ್ವಂ ಕೇಶವಪ್ರಿಯೇ ।<br>ಕೇಶವಾರ್ಥಂ ಚಿನೋಮಿ ತ್ವಾಂ ವರದಾ ಭವ ಶೋಭನೇ ॥<br>ಮೋಕ್ಷೈಕಹೇತೋರ್ಧರಣಿಪ್ರಸೂತೇ ವಿಷ್ಣೋಃ ಸಮಸ್ತಸ್ಯ ಗುರೋಃ ಪ್ರಿಯೇ ತೇ ।<br>ಆರಾಧನಾರ್ಥಂ ಪುರುಷೋತ್ತಮಸ್ಯ ಲುನಾಮಿ ಪತ್ರಂ ತುಲಸಿ ಕ್ಷಮಸ್ವ ॥</p><p class="src">O Tulasi, born of the nectar and always dear to Keshava, I pluck you for His worship. Be gracious to us. Dear to Vishnu, forgive me for plucking your leaf. <a href="achara.html#tulasi">Source, and the rules</a> · <a href="read.html#tulasi-stotram">Tulasi Stotram, 15 verses</a></p></details><p class="ddm"><a href="achara.html#today">Other days, the rules and their sources</a></p>`)};
/* the same day at a second place, for family elsewhere: chosen under the panchangam */
let ask2=false,said2='';
const second=L=>{const p=UT.place2(),k=store.get('ct-place2',''),X=p&&UT.panchang(UT.today(p)),o=x=>new Intl.DateTimeFormat('en-US',{timeZone:p.tz,...x}).format(new Date());
  return `<div class="two"><label for="wh2">Second place</label><select id="wh2"><option value="">None</option>${typeof k==='object'&&p?`<option value="=" selected>${esc(p.name)}</option>`:''}<option value="city"${ask2?' selected':''}>Type a city…</option>${Object.entries(UT.A.PLACES).map(([i,x])=>`<option value="${i}"${k===i&&!ask2?' selected':''}>${esc(x.name)}</option>`).join('')}</select>${ask2?'<input id="city2" type="text" list="cities2" placeholder="City" aria-label="City of the second place" autocomplete="off"><datalist id="cities2"></datalist>':''}<span id="wh2m" role="status">${esc(said2)}</span></div>`
   +(p?`<div class="at2"><h3>${esc(p.name)}</h3><p>${o({weekday:'long',month:'long',day:'numeric'})}, ${o({hour:'numeric',minute:'2-digit',timeZoneName:'short'})}</p>${L(X.short)}${doDont(p,1)}<details class="tm"><summary>Full panchangam, ${esc(p.name)}</summary>${L(X.rest)}</details></div>`:'')};
const panch=()=>{const X=UT.panchang(UT.today(P())),L=R=>`<dl>${R.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>`;
  return `<section class="pan" aria-label="Panchangam and sankalpam of the day"><div>${L(X.short)}${doDont(P())}<details id="pan"${store.get('ct-pan',0)?' open':''}><summary>Full panchangam</summary>${L(X.rest)}<p>From sunrise to the next sunrise.</p></details><details class="tm" id="psrc"><summary>Source</summary><p class="src">${UT.reck()} <a href="settings.html#panchangam">Change it, or add your own copy</a><span id="own"></span></p></details>${second(L)}</div>${sank()}</section>`};
const own=async()=>{const f=await UT.copy.get(),o=$('own');if(f&&o)o.innerHTML=` · <a href="${UT.copy.url(f)}" target="_blank" rel="noopener">Open my copy: ${esc(f.name)}</a>`};
const today=()=>{day=parayana();const soon=soonest();$('now').innerHTML=placeRow()+panch()+(last?tcard(esc(/\.html#/.test(last.hash)?last.hash:'read.html#'+last.hash),'Continue reading',esc(last.name),esc(last.at)):tcard('read.html#sundarakandam','Start reading','Sundara Kandam','68 sargas, 2,865 verses'))
 +(day?tcard('read.html#parayana-day/'+day.n,'41-day parayana',`Day ${day.n}: ${day.sargas.length>1?'sargas':'sarga'} ${day.sargas.join(' and ')}`,'','Sankalpam, opening shlokas, sargas, closing shlokas'):'')
 +(margazhi()?tcard(shortTo()+'/'+margazhi(),'Margazhi',`Thiruppaavai ${margazhi()}, short`,'','With the verses before and after it, the first, the last two and Thiruppallaandu'):'')
 +(adhyayana()?tcard('adhyayana.html','Adhyayana Utsavam',`Day ${adhyayana()} of 21`,'','Divya Prabandham: taniyans, texts, closing verses, sattrumurai'):'')
 +dueCard()+festCard()
 +(soon.length?tcard('birthdays.html','Star birthday',esc(soon[0][1].n),soon[0][0].days===0?'today':soon[0][0].days===1?'tomorrow':UT.show(soon[0][0].D)+(soon.length>1?` · ${soon.length-1} more this week`:'')):'');letters();own()};
today();
$('now').addEventListener('click',e=>{const b=e.target.closest('[data-let]');if(b)speak(b.dataset.let)});
$('now').addEventListener('toggle',e=>{if(e.target.id==='snk')store.set('ct-snk',e.target.open?1:0)},true);
$('now').addEventListener('toggle',e=>{if(e.target.id==='pan')store.set('ct-pan',e.target.open?1:0)},true);
const placed=k=>{store.set('ct-place',k);today();draw();$('wh').focus()};
/* the second place: from the list, or a city found in the list of towns */
let hits2=[];const find2=()=>UT.towns.load().then(()=>{const t=$('city2');if(!t)return;hits2=t.value.trim().length>1?UT.towns.find(t.value):[];$('cities2').innerHTML=hits2.map(x=>`<option value="${esc(x.name)}"></option>`).join('')});
const set2=v=>{ask2=false;store.set('ct-place2',v);today();$('wh2').focus({preventScroll:true})};
$('now').addEventListener('input',e=>{if(e.target.id==='city2')find2()});
$('now').addEventListener('change',e=>{const v=e.target.value;if(e.target.id==='wh2'){said2='';if(v==='city'){ask2=true;today();$('city2').focus({preventScroll:true});UT.towns.load()}else if(v!=='=')set2(v)}
  else if(e.target.id==='city2'&&v.trim())find2().then(()=>{const f=UT.towns.fold,x=hits2.find(x=>f(x.name)===f(v))||(hits2.length===1?hits2[0]:null);if(x){said2='';set2(x.key||{name:x.name,lat:x.lat,lon:x.lon,tz:x.tz})}else $('wh2m').textContent=hits2.length?'Choose one from the list.':'Not found. Try a larger town nearby.'})});
$('now').addEventListener('change',e=>{if(e.target.id!=='wh')return;const v=e.target.value;if(v==='city'){location.href='settings.html#place';return}if(v!=='ask')return placed(v);
  const say=t=>{today();$('whm').textContent=t};say('Finding your location…');if(!navigator.geolocation)return say('This browser cannot give the location. Choose the nearest place.');
  navigator.geolocation.getCurrentPosition(g=>{store.set('ct-here',{lat:+g.coords.latitude.toFixed(2),lon:+g.coords.longitude.toFixed(2),tz:Intl.DateTimeFormat().resolvedOptions().timeZone});placed('here');$('whm').textContent='Saved on this device, to about a kilometre.'},()=>say('The location was not given. Choose the nearest place.'),{timeout:15000})});
/* a page left open: the time and the day move on */
addEventListener('visibilitychange',()=>{if(!document.hidden&&!/^(wh2?|city2)$/.test(document.activeElement?.id||''))today()});
$('count').textContent=Object.keys(WORKS).length.toLocaleString('en');
pick(location.hash.slice(1));
/* inside the search box of another page (find.js): only the results, and their links open in the whole window */
if(new URLSearchParams(location.search).has('find')&&window!==top){document.body.classList.add('find');const b=document.createElement('base');b.href='index.html';b.target='_top';document.head.append(b);
  addEventListener('message',e=>{if(e.source!==parent||typeof e.data?.find!=='string')return;$('q').value=e.data.find;draw();scrollTo(0,0)});
  document.addEventListener('click',e=>{if(e.target.closest('a')&&!e.metaKey&&!e.ctrlKey)setTimeout(()=>parent.postMessage('found','*'))})}
document.fonts.ready.then(toThousand);
}
/* the QR code of the site */
{const d=document.getElementById('qrd'),b=document.getElementById('qr'),at='https://tirumalem.github.io/Sundarakandam/preview/';if(d&&b){const by=id=>document.getElementById(id);
 b.addEventListener('click',()=>d.showModal());by('qrx').addEventListener('click',()=>d.close());d.addEventListener('click',e=>{if(e.target===d)d.close()});
 if(navigator.share){by('qrshare').hidden=false;by('qrshare').addEventListener('click',()=>navigator.share({title:'Srivaishnava Documents',url:at}).catch(()=>{}))}
 by('qrsave').addEventListener('click',()=>{const c=document.createElement('canvas');c.width=c.height=1100;c.getContext('2d').drawImage(d.querySelector('img'),0,0,1100,1100);const a=document.createElement('a');a.href=c.toDataURL('image/png');a.download='srivaishnava-documents-qr.png';document.body.append(a);a.click();a.remove()})}}
