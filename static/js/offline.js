"use strict";
let csrf = "";
const out = document.getElementById("result");
const login = document.getElementById("login");
function enable(active) {
  for (const id of ["risk","verify","logout"]) document.getElementById(id).disabled = !active;
}
async function post(path, body) {
  const r = await fetch(path,{method:"POST",headers:{"Content-Type":"application/json","X-CSRF-Token":csrf},body:JSON.stringify(body)});
  const data = await r.json();
  if (!r.ok) throw new Error(data.error || "Request failed");
  return data;
}
async function action(fn) {
  try { out.textContent = JSON.stringify(await fn(),null,2); }
  catch(e) { out.textContent = e.message; }
}
login.addEventListener("submit", e => {
  e.preventDefault();
  action(async () => {
    const data = Object.fromEntries(new FormData(login));
    login.reset();
    csrf = (await post("/login",data)).csrf;
    enable(true);
    return {status:"Signed in"};
  });
});
document.getElementById("risk").onclick = () => action(() => post("/api/v1/risk",{}));
document.getElementById("history").onsubmit = e => {
  e.preventDefault();
  action(() => post("/api/v1/history/verify",JSON.parse(new FormData(e.target).get("record"))));
};
document.getElementById("logout").onclick = () => action(async () => {
  await post("/logout",{}); csrf=""; enable(false); return {status:"Signed out"};
});
