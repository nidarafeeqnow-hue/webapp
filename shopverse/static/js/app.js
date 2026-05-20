const csrfToken = () => document.querySelector("[name=csrfmiddlewaretoken]")?.value || "";

function showToast(message, type = "success") {
  const stack = document.getElementById("toast-stack");
  if (!stack) return;
  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.textContent = message;
  stack.appendChild(toast);
  setTimeout(() => toast.remove(), 3500);
}

document.querySelector(".menu-toggle")?.addEventListener("click", () => {
  document.querySelector("[data-menu]")?.classList.toggle("open");
});

const savedTheme = localStorage.getItem("theme");
if (savedTheme) document.documentElement.dataset.theme = savedTheme;
document.getElementById("theme-toggle")?.addEventListener("click", () => {
  const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = next;
  localStorage.setItem("theme", next);
});

document.querySelectorAll(".ajax-cart-form").forEach((form) => {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = form.querySelector("button");
    button.disabled = true;
    const original = button.textContent;
    button.textContent = "Adding...";
    try {
      const response = await fetch(form.action, {
        method: "POST",
        body: new FormData(form),
        headers: { "X-Requested-With": "XMLHttpRequest", "X-CSRFToken": csrfToken() },
      });
      if (!response.ok) throw new Error("Request failed");
      const data = await response.json();
      document.getElementById("cart-count").textContent = data.count;
      showToast(data.message || "Cart updated.");
    } catch {
      showToast("Please login before adding items to cart.", "error");
      window.location.href = "/accounts/login/";
    } finally {
      button.disabled = false;
      button.textContent = original;
    }
  });
});

document.querySelectorAll(".ajax-quantity-form").forEach((form) => {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const response = await fetch(form.action, {
      method: "POST",
      body: new FormData(form),
      headers: { "X-Requested-With": "XMLHttpRequest", "X-CSRFToken": csrfToken() },
    });
    if (!response.ok) return showToast("Could not update quantity.", "error");
    const data = await response.json();
    form.closest("[data-cart-item]").querySelector("[data-line-total]").textContent = `₹${data.line_total}`;
    document.getElementById("cart-total").textContent = `₹${data.cart_total}`;
    showToast("Cart updated.");
  });
});

setTimeout(() => {
  document.querySelectorAll(".toast").forEach((toast) => toast.remove());
}, 4500);
