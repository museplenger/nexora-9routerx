(function(){
  var dict={"Dashboard":"Dasbor","Providers":"Penyedia","Provider":"Provider","Models":"Model","API Keys":"Kunci API","Settings":"Pengaturan","Profile":"Profil","Language":"Bahasa","Webhooks":"Webhook","Proxy Pools":"Proxy Pool","Combos":"Combo","Usage":"Pemakaian","Statistics":"Statistik","Overview":"Ringkasan","Connections":"Koneksi","Add Provider":"Tambah Provider","Add Custom Provider":"Tambah Provider Custom","Create":"Buat","Save":"Simpan","Cancel":"Batal","Delete":"Hapus","Edit":"Ubah","Search":"Cari","Name":"Nama","Active":"Aktif","Inactive":"Nonaktif","Enabled":"Aktif","Disabled":"Nonaktif","Logout":"Keluar","Login":"Masuk","Password":"Kata Sandi","General":"Umum","Appearance":"Tampilan","Theme":"Tema","Dark":"Gelap","Light":"Terang","Advanced Features":"Fitur Lanjutan","ADVANCED FEATURES":"FITUR LANJUTAN","Total Requests":"Total Permintaan","Success Rate":"Tingkat Sukses","No data":"Tidak ada data","Loading...":"Memuat...","Refresh":"Muat Ulang","Copy":"Salin","Back":"Kembali","Close":"Tutup","Confirm":"Konfirmasi","Endpoint & Key":"Endpoint & Kunci","Combo & Vision Adapter":"Combo & Adaptor Vision","Quota Tracker":"Pelacak Kuota","Token Saver":"Penghemat Token","CLI Tools":"Alat CLI","Security":"Keamanan","Security Log":"Log Keamanan","Audit Log":"Log Audit","Free Tier":"Paket Gratis","Web Executors":"Eksekutor Web","Not connected":"Tidak terhubung","Connected":"Terhubung","How to set it":"Cara mengaturnya","Media Providers":"Penyedia Media","Text to Image":"Teks ke Gambar","Text To Speech":"Teks ke Suara","Speech To Text":"Suara ke Teks","Custom Providers (OpenAI, Anthropic, Embedding)":"Provider Custom (OpenAI, Anthropic, Embedding)","Sponsorship":"Sponsor","Model Combos":"Combo Model","Search combos...":"Cari combo...","Reconcile rules":"Aturan rekonsiliasi","Tokens over time":"Token dari waktu ke waktu","No requests recorded":"Belum ada permintaan","Estimated, not actual":"Perkiraan, bukan aktual","Unused":"Tidak digunakan","Sort":"Urutkan","Newest":"Terbaru","Import":"Impor","All":"Semua","Today":"Hari Ini","SYSTEM":"SISTEM","System":"Sistem","Skills":"Skill","Console Log":"Log Konsol","providers & endpoints":"penyedia & endpoint","Manage your AI provider connections":"Kelola koneksi penyedia AI kamu","Search providers...":"Cari penyedia...","Test All":"Tes Semua","Show all":"Tampilkan semua","No connections":"Belum ada koneksi","combos & vision adapter":"combo & adaptor vision","Create Combo":"Buat Combo","usage & analytics":"pemakaian & analitik","Model Usage":"Pemakaian Model","Requests by Provider":"Permintaan per Penyedia","Token Share":"Pembagian Token","Recent Requests":"Permintaan Terakhir","Live traffic feed":"Umpan trafik langsung","Add Model":"Tambah Model","Credential encryption: OFF":"Enkripsi kredensial: NONAKTIF","sign in":"Masuk"};
  var busy=false;
  function apply(){
    if(busy) return; busy=true;
    try{
      document.title='Nexora 9RouterX';
      var walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),n;
      while(n=walker.nextNode()){
        var t=n.nodeValue.trim();
        if(dict[t]) n.nodeValue=n.nodeValue.replace(t,dict[t]); else if(t==='SYSTEM') n.nodeValue=n.nodeValue.replace('SYSTEM','SISTEM');
        else if(/9RouterX|9Router/.test(t)&&!/Nexora/.test(t)) n.nodeValue=n.nodeValue.replace(/9RouterX|9Router/g,'Nexora 9RouterX');
      }
      document.querySelectorAll('input[placeholder]').forEach(function(i){if(dict[i.placeholder])i.placeholder=dict[i.placeholder];});
      // logo sidebar
      document.querySelectorAll('img').forEach(function(img){
        var r=img.getBoundingClientRect();
        if(r.top<220&&r.left<220&&r.width>20&&r.width<90&&!img.src.includes('telegram-logo')){img.src='/telegram-logo.jpg';img.style.borderRadius='10px';img.style.objectFit='cover';}
      });
      var tg=document.getElementById('tg-connect-menu');
    if(tg&&!tg.querySelector('[data-tg]')){var old=tg.querySelector('svg,i');if(old){var par=old.parentNode;old.remove();var sp=document.createElement('span');sp.dataset.tg='1';sp.innerHTML='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/></svg>';par.insertBefore(sp,par.firstChild);}}
    // menu Telegram Connect
      if(!document.getElementById('tg-connect-menu')){
        var els=[].slice.call(document.querySelectorAll('a,button,div,span'));
        var hook=els.find(function(e){return e.children.length===0&&(e.textContent.trim()==='Webhook'||e.textContent.trim()==='Webhooks');});
        if(hook){
          var item=hook.closest('a')||hook.parentElement;
          if(item&&item.parentElement){
            var clone=item.cloneNode(true); clone.id='tg-connect-menu';
            clone.querySelectorAll('*').forEach(function(x){if(x.children.length===0&&(x.textContent.trim()==='Webhook'||x.textContent.trim()==='Webhooks'))x.textContent='Telegram Connect';});
            var svg=clone.querySelector('svg,i');
            if(svg){var par2=svg.parentNode;svg.remove();var im=document.createElement('span');im.innerHTML='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/></svg>';par2.insertBefore(im,par2.firstChild);} if(false) svg.outerHTML='<svg width="20" height="20" viewBox="0 0 24 24" style="flex:none"><circle cx="12" cy="12" r="12" fill="#229ED9"/><path fill="#fff" d="M17.5 6.5 5.8 11c-.8.3-.8 1.4.1 1.7l3 1 1.2 3.7c.2.6 1 .8 1.5.3l1.7-1.6 3.2 2.4c.6.4 1.4.1 1.6-.6l1.9-9.9c.2-.9-.7-1.6-1.5-1.5z"/></svg>';
            if(clone.tagName==='A') clone.href='/telegram-connect';
            clone.addEventListener('click',function(e){e.preventDefault();location.href='/telegram-connect';});
            clone.innerHTML='<span style="display:inline-flex;flex:none"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/></svg></span><span>Telegram Connect</span>'; item.parentElement.insertBefore(clone,item.nextSibling);
          }
        }
      }

      // sembunyikan kartu sponsor terpotong
      document.querySelectorAll('div,a,h1,h2,h3,span,p').forEach(function(e){if(/Your Logo|Sponsorship|^Sponsor$/.test(e.textContent.trim())&&e.children.length<3){var c=e.closest('div');for(var i=0;i<4&&c;i++){if(c.getBoundingClientRect().height>40&&c.getBoundingClientRect().height<220){c.style.display='none';break;}c=c.parentElement;}}});
      // sidebar bisa gulir
      document.querySelectorAll('aside,nav').forEach(function(e){e.style.overflowY='auto';});

      // arahkan tautan bawaan ke punya Nexora
      document.querySelectorAll('a').forEach(function(a){
        var t=a.textContent.trim().toLowerCase(),h=a.href||'';
        if(t==='docs'||t==='dokumentasi') a.href='https://github.com/museplenger/nexora-9routerx#readme';
        else if(t==='github') a.href='https://github.com/museplenger/nexora-9routerx';
        else if(/telegram|aiclub/.test(t)||/t\.me/.test(h)) a.href='https://t.me/NexoraRounter';
        else if(/github\.com/.test(h)) a.href='https://github.com/museplenger/nexora-9routerx';
      });
      document.querySelectorAll('button,div,span').forEach(function(e){
        if(e.children.length===0&&/Bergabung di Telegram/.test(e.textContent)) e.textContent='Bergabung di Telegram — Nexora';
      });

      document.querySelectorAll('*').forEach(function(e){
        if(e.children.length===0&&/^Sponsor/i.test(e.textContent.trim())){
          var c=e; for(var i=0;i<6&&c.parentElement;i++){c=c.parentElement; var h=c.getBoundingClientRect().height; if(h>60&&h<320){c.style.display='none';break;}}
        }
      });
    }catch(e){}
    busy=false;
  }
  var timer=null;
  function schedule(){ if(timer) return; timer=setTimeout(function(){timer=null;apply();},400); }
  apply();
  new MutationObserver(schedule).observe(document.body,{childList:true,subtree:true}); setInterval(apply,2000); var lastPath=location.pathname; setInterval(function(){if(location.pathname!==lastPath){lastPath=location.pathname;window.scrollTo(0,0);document.querySelectorAll('main,div').forEach(function(e){if(e.scrollTop>0)e.scrollTop=0;});}},300);
})();
