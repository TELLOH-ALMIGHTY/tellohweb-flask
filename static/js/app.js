document.addEventListener("DOMContentLoaded", function () {
  // Menu mobile (sidebar)
  const menuBtn = document.getElementById("menu-btn");
  const sidebar = document.getElementById("sidebar");
  if (menuBtn && sidebar) {
    menuBtn.addEventListener("click", () => sidebar.classList.toggle("open"));
    document.addEventListener("click", (e) => {
      if (
        sidebar.classList.contains("open") &&
        !sidebar.contains(e.target) &&
        !menuBtn.contains(e.target)
      ) {
        sidebar.classList.remove("open");
      }
    });
  }

  // Fermeture des messages flash
  document.querySelectorAll(".alert-close").forEach((btn) => {
    btn.addEventListener("click", () => btn.closest(".alert").remove());
  });

  // Tri dynamique du catalogue
  const sortSelect = document.getElementById("sort-select");
  if (sortSelect) {
    sortSelect.addEventListener("change", () => {
      const url = new URL(window.location.href);
      url.searchParams.set("sort", sortSelect.value);
      window.location.href = url.toString();
    });
  }

  // Affichage dynamique du champ numéro Mobile Money sur /commande
  const paymentRadios = document.querySelectorAll('input[name="payment_method"]');
  const momoBox = document.getElementById("momo-phone-box");
  const momoInput = document.getElementById("payment-phone");
  function syncPaymentFields() {
    if (!momoBox) return;
    const checked = document.querySelector('input[name="payment_method"]:checked');
    const isMobile = checked && (checked.value === "mtn_momo" || checked.value === "orange_money");
    momoBox.classList.toggle("hidden", !isMobile);
    if (momoInput) momoInput.required = Boolean(isMobile);
  }
  if (paymentRadios.length) {
    paymentRadios.forEach((r) => r.addEventListener("change", syncPaymentFields));
    syncPaymentFields();
  }

  // Modale d'édition produit dans l'espace admin
  const editModal = document.getElementById("edit-modal");
  const editForm = document.getElementById("edit-form");
  document.querySelectorAll("[data-edit-product]").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (!editModal || !editForm) return;
      const d = btn.dataset;
      editForm.action = d.action;
      document.getElementById("edit-name").value = d.name || "";
      document.getElementById("edit-category").value = d.category || "hitech";
      document.getElementById("edit-price").value = d.price || "0";
      document.getElementById("edit-stock").value = d.stock || "0";
      document.getElementById("edit-image-url").value = d.image || "";
      document.getElementById("edit-description").value = d.description || "";
      editModal.classList.add("open");
    });
  });

  document.querySelectorAll("[data-close-modal]").forEach((btn) => {
    btn.addEventListener("click", () => {
      btn.closest(".modal-backdrop").classList.remove("open");
    });
  });

  if (editModal) {
    editModal.addEventListener("click", (e) => {
      if (e.target === editModal) editModal.classList.remove("open");
    });
  }
});
