const products = [
  {id:1,name:"Berry Cloud",category:"fruit",price:149,desc:"Strawberry · Vanilla · A little sparkle",emoji:"🍓",bg:"#f9dce5",tag:"BESTSELLER"},
  {id:2,name:"Choco Therapy",category:"chocolate",price:169,desc:"Dark chocolate · Fudge · Cocoa nibs",emoji:"🍫",bg:"#ead7cc",tag:"RICH & LOVELY"},
  {id:3,name:"Mango Tango",category:"fruit",price:159,desc:"Alphonso mango · Cream · Sunshine",emoji:"🥭",bg:"#f9e5ad",tag:"SEASONAL"},
  {id:4,name:"Vanilla Daydream",category:"classic",price:129,desc:"Madagascar vanilla · Soft & silky",emoji:"🍦",bg:"#f4e9d6",tag:"THE CLASSIC"},
  {id:5,name:"Purple Haze",category:"fruit",price:179,desc:"Blueberry · Blackcurrant · Swirl",emoji:"🫐",bg:"#e2d9f3",tag:"FAN FAVOURITE"},
  {id:6,name:"Cookie Crush",category:"chocolate",price:169,desc:"Cookie crumble · Chocolate chips",emoji:"🍪",bg:"#e9d9ce",tag:"CRUNCH TIME"},
  {id:7,name:"Pistachio Pop",category:"classic",price:189,desc:"Roasted pistachio · Sea salt",emoji:"💚",bg:"#dce9d4",tag:"SMALL BATCH"},
  {id:8,name:"Peach Please",category:"fruit",price:159,desc:"Sweet peach · Greek yoghurt",emoji:"🍑",bg:"#f7dfd1",tag:"NEW FLAVOUR"}
];
let cart = [];
const grid = document.getElementById("productGrid");
const cartDrawer = document.getElementById("cartDrawer");
const overlay = document.getElementById("cartOverlay");
const toastEl = document.getElementById("toast");
let toastTimer;

function renderProducts(filter="all"){
  const shown = products.filter(p=>filter==="all" || p.category===filter);
  grid.innerHTML = shown.map(p=>`
    <article class="product-card">
      <div class="product-visual" style="background:${p.bg}">
        <span class="product-tag">${p.tag}</span><span class="product-emoji" aria-hidden="true">${p.emoji}</span>
      </div>
      <div class="product-info"><h3>${p.name}</h3><strong>₹${p.price}</strong></div>
      <p class="product-desc">${p.desc}</p>
      <button class="add-btn" data-add="${p.id}">＋ Add to bag</button>
    </article>`).join("");
}
function showToast(message){
  toastEl.textContent=message;toastEl.classList.add("show");
  clearTimeout(toastTimer);toastTimer=setTimeout(()=>toastEl.classList.remove("show"),2200);
}
function addToCart(id,qty=1){
  const p=products.find(x=>x.id===id);if(!p)return;
  const found=cart.find(x=>x.id===id);
  if(found)found.qty+=qty;else cart.push({...p,qty});
  updateCart();showToast(`${p.name} added to your happy bag!`);
}
function updateCart(){
  const count=cart.reduce((n,x)=>n+x.qty,0),total=cart.reduce((n,x)=>n+x.price*x.qty,0);
  document.getElementById("cartCount").textContent=count;
  document.getElementById("drawerCount").textContent=`(${count})`;
  document.getElementById("cartTotal").textContent=`₹${total}`;
  const wrap=document.getElementById("cartItems");
  if(!cart.length){wrap.innerHTML='<div class="empty-cart"><span>🍦</span><h4>Your bag is looking chilly.</h4><p>Add a scoop to warm things up.</p></div>';return;}
  wrap.innerHTML=cart.map(x=>`<div class="cart-item"><div class="cart-item-emoji" style="background:${x.bg}">${x.emoji}</div><div><h4>${x.name}</h4><small>₹${x.price} each</small><div class="qty-controls"><button data-qty="${x.id}" data-delta="-1" aria-label="Remove one">−</button><span>${x.qty}</span><button data-qty="${x.id}" data-delta="1" aria-label="Add one">＋</button></div></div><strong>₹${x.price*x.qty}</strong></div>`).join("");
}
function openCart(){cartDrawer.classList.add("open");overlay.classList.add("show");cartDrawer.setAttribute("aria-hidden","false");}
function closeCart(){cartDrawer.classList.remove("open");overlay.classList.remove("show");cartDrawer.setAttribute("aria-hidden","true");}
document.getElementById("filters").addEventListener("click",e=>{
  const btn=e.target.closest("[data-filter]");if(!btn)return;
  document.querySelectorAll(".filter").forEach(x=>x.classList.remove("active"));btn.classList.add("active");renderProducts(btn.dataset.filter);
});
grid.addEventListener("click",e=>{const btn=e.target.closest("[data-add]");if(btn)addToCart(Number(btn.dataset.add));});
document.getElementById("cartItems").addEventListener("click",e=>{
  const btn=e.target.closest("[data-qty]");if(!btn)return;
  const item=cart.find(x=>x.id===Number(btn.dataset.qty));if(!item)return;
  item.qty+=Number(btn.dataset.delta);if(item.qty<=0)cart=cart.filter(x=>x.id!==item.id);updateCart();
});
document.getElementById("openCart").addEventListener("click",openCart);
document.getElementById("closeCart").addEventListener("click",closeCart);
overlay.addEventListener("click",closeCart);
document.getElementById("checkoutBtn").addEventListener("click",()=>{
  if(!cart.length){showToast("Your bag is empty — pick a scoop first!");return;}
  const total=cart.reduce((n,x)=>n+x.price*x.qty,0);
  alert(`Thanks for choosing Chillora! 🍦\\n\\nYour demo order total is ₹${total}.\\nThis is a frontend demo — connect a payment gateway and backend to accept real orders.`);
});
document.getElementById("addCombo").addEventListener("click",()=>{addToCart(1);addToCart(4);showToast("Happy combo added — two scoops of joy!");});
document.getElementById("newsletterForm").addEventListener("submit",e=>{
  e.preventDefault();const email=document.getElementById("emailInput");
  document.getElementById("newsletterMessage").textContent=`You're on the list, ${email.value}! See you on the sweet side.`;
  email.value="";
});
document.getElementById("menuToggle").addEventListener("click",()=>document.getElementById("mainNav").classList.toggle("open"));
document.querySelectorAll("#mainNav a").forEach(a=>a.addEventListener("click",()=>document.getElementById("mainNav").classList.remove("open")));
renderProducts();updateCart();
