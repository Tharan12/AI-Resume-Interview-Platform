(() => {
 const toggle=document.getElementById('themeToggle');
 if(localStorage.getItem('nova-theme')==='light') document.body.classList.add('light');
 if(toggle){toggle.textContent=document.body.classList.contains('light')?'☾':'☼';toggle.addEventListener('click',()=>{document.body.classList.toggle('light');const light=document.body.classList.contains('light');localStorage.setItem('nova-theme',light?'light':'dark');toggle.textContent=light?'☾':'☼';});}
 const menu=document.getElementById('mobileMenu'); if(menu) menu.addEventListener('click',()=>document.querySelector('.nav-links').classList.toggle('open'));
})();
