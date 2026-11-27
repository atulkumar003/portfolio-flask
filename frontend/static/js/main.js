// Dark / light theme toggle (remembers the choice)
const html = document.documentElement;
const btn = document.getElementById("themeBtn");
const saved = localStorage.getItem("theme");
if (saved) html.setAttribute("data-bs-theme", saved);
function label() {
  btn.textContent = html.getAttribute("data-bs-theme") === "dark" ? "Light mode" : "Dark mode";
}
label();
btn.addEventListener("click", () => {
  const next = html.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
  html.setAttribute("data-bs-theme", next);
  localStorage.setItem("theme", next);
  label();
});

// Simple contact form check before sending
const form = document.getElementById("contactForm");
if (form) {
  form.addEventListener("submit", (e) => {
    const email = form.email.value.trim();
    if (!form.name.value.trim() || !email.includes("@") || !form.body.value.trim()) {
      e.preventDefault();
      alert("Please fill in your name, a valid email and a message.");
    }
  });
}
