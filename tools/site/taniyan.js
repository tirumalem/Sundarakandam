/* Another taniyan of Naachchiyaar Thirumozhi, by the first jiyar of Vaanamaamalai. It is in neither prapatti.com book of taniyans (Vadakalai, Thenkalai);
   koyil.org prints it and says it is recited in the Paandiya country, so it is shown only with the Thenkalai taniyans, and says so.
   Text: https://divyaprabandham.koyil.org/index.php/2024/06/nachchiyar-thirumozhi-thaniyan-2/ , written here with the letters of the other taniyans.
   Four lines: Kannada, Tamil, English, Devanagari, IAST. - before a letter joined to the word before, {z:..} and {r:..} for the letters in colour */
const TAN2=(()=>{const L=[
  ['ಕೋಲ-ಚ್ಚು|ರಿ ಶಂಗೈ ಮಾಯನ್ ಶೆವ್ವಾಯಿನ್ ಗುಣಂ','கோல-ச்| சுரி சங்கை மாயன் செவ்வாயின் குணம்','kōla-cch|uri sangai maayan sevvaayin guṇam','कोल-च्चु|रि शंगै मायन् शॆव्वायिन् गुणम्','kōla-cc|uri śaṅgai māyan śevvāyin guṇam'],
  ['ವಿನವುಂ ಶೀಲತ್ತಿನಳ್ ತೆನ್ ತಿರುಮಲ್ಲಿ ನಾಡಿ ಶೆ{z:ಯುಂ}ಗು{z:ಯ}ಲ್ ಮೇಲ್','வினவும் சீலத்தினள் தென் திருமல்லி நாடி செழுங்குழல் மேல்','vinavum seelatthinaḷ then thirumalli naaḍi se{z:zh}ungu{z:zh}al mēl','विनवुम् शीलत्तिनळ् तॆन् तिरुमल्लि नाडि शॆ{z:ऴुं}गु{z:ऴ}ल् मेल्','vinavum śīlattinaḷ ten tirumalli nāḍi śeḻuṅguḻal mēl'],
  ['ಮಾಲೈ-ತ್ತೊ|ಡೈ ತೆನ್ ಅರಂಗರುಕ್ಕು ಈಯುಂ ಮದಿಪ್ಪುಡೈಯ','மாலை-த்| தொடை தென் அரங்கருக்கு ஈயும் மதிப்புடைய','maalai-tth|oḍai then arangarukku eeyum madhippuḍaiya','मालै-त्तॊ|डै तॆन् अरंगरुक्कु ईयुम् मदिप्पुडैय','mālai-tt|oḍai ten araṅgarukku īyum madippuḍaiya'],
  ['ಶೋಲೈ-ಕ್ಕಿ|ಳಿ ಅವಳ್ ತೂಯ ನ{r:ರ್ಪಾ}ದಂ ತುಣೈ ನಮಕ್ಕೇ','சோலை-க்| கிளி அவள் தூய நற்பாதம் துணை நமக்கே','sōlai-kk|iḷi avaḷ thooya na{r:r}paadham thuṇai namakkē','शोलै-क्कि|ळि अवळ् तूय न{r:ऱ्पा}दम् तुणै नमक्के','śōlai-kk|iḷi avaḷ tūya naṟpādam tuṇai namakkē']];
  const hy='<span class="hy">-</span><span class="ns"> </span>',line=(t,ta)=>t.replace(/-([^|]*)\|/,(_,j)=>`${ta?'':hy}<span class="j">${j}</span>`).replace(/\{([zr]):(.*?)\}/g,(_,c,x)=>`<span class="${c==='z'?'zh':c}">${x}</span>`);
  const T=[0,1,2,3,4].map(i=>L.map(l=>line(l[i],i===1))),blk=(c,n,i)=>`<div class="blk ${c}"><p class="lbl">${n}</p>${T[i].map(l=>`<p class="ln">${l}</p>`).join('')}</div>`;
  return{lines:T.slice(0,3).map(l=>l.map(x=>`<p>${x}</p>`).join('')),
    /* the acharya.org texts have Devanagari where the prapatti.com ones have Tamil */
    item:dev=>`<section class="verse" id="t2"><div class="num">T2<span>taniyan · Tamil</span></div><div><p class="by">ponnadikkaal jeeyar arulich cheydhadhu</p>${dev?blk('dev','Devanagari',3):blk('tam','தமிழ் · Tamil',1)}${blk('kan','ಕನ್ನಡ · Kannada',0)}${blk('iast','English (IAST)',4)}${blk('simp','English',2)}</div></section>`,
    note:'<p class="tn">Another taniyan, by the first jiyar of Vaanamaamalai. It is <a href="https://divyaprabandham.koyil.org/index.php/2024/06/nachchiyar-thirumozhi-thaniyan-2/" target="_blank" rel="noopener">recited in the Paandiya country</a>, and is not in the usual books. Follow your acharya and elders.</p>'}})();
