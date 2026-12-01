
document.addEventListener("DOMContentLoaded", function () {
  setupCountryFilter();       // main.html
  setupPhotoSwitcher();       // product_detail.html
  setupProductPreview();      // register_product.html
  setupReviewForm();          // write_review.html
  setupSignupForm();  
  setupRequestForm();         // request_new.html
  setupConfirmForms();        // request_detail.html (accept / received / cancel)        // signup.html
});


/* ---------- Shared helper: check a chosen image file ---------- */
const ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"];
const MAX_IMAGE_SIZE = 5 * 1024 * 1024; // 5 MB, same limit as the server

function checkImageFile(file) {
  if (!ALLOWED_IMAGE_TYPES.includes(file.type)) {
    return "Choose a JPG, PNG, or WebP image.";
  }
  if (file.size > MAX_IMAGE_SIZE) {
    return "That picture is too big. Choose one under 5 MB.";
  }
  return "";
}


function setupCountryFilter() {
  const buttons = document.querySelectorAll(".chips button[data-country]");
  if (buttons.length === 0) return;

  buttons.forEach(function (button) {
    button.addEventListener("click", function () {
      const country = button.dataset.country;
      window.location.href = country === "All"
        ? "/"
        : "/?country=" + encodeURIComponent(country);
    });
  });
}



function setupPhotoSwitcher() {
  const mainPhoto = document.getElementById("main-photo");
  const imageButtons = document.querySelectorAll("[data-image]");
  if (!mainPhoto || imageButtons.length === 0) return;

  imageButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      mainPhoto.src = button.dataset.image;

      // highlight the photo button that was clicked
      imageButtons.forEach(function (b) { b.classList.remove("chip-on"); });
      button.classList.add("chip-on");
    });
  });
}


function setupProductPreview() {
  const previewCard = document.getElementById("preview-card");
  if (!previewCard) return;

  const nameInput = document.getElementById("name");
  const priceInput = document.getElementById("price");
  const countryInput = document.getElementById("country");
  const imageInput = document.getElementById("image");
  const statusInputs = document.getElementsByName("status");

  function updatePreview() {
    document.getElementById("preview-name").textContent =
        nameInput.value.trim() || "Snack name";

    document.getElementById("preview-price").textContent =
        priceInput.value ? "₩" + Number(priceInput.value).toLocaleString() : "₩—";

    document.getElementById("preview-country").textContent = countryInput.value;
    previewCard.className = "card product-card country-" + countryInput.value.toLowerCase();

    for (let i = 0; i < statusInputs.length; i++) {
      if (statusInputs[i].checked) {
        document.getElementById("preview-status").textContent = statusInputs[i].value;
      }
    }
  }

  nameInput.addEventListener("input", updatePreview);
  priceInput.addEventListener("input", updatePreview);
  countryInput.addEventListener("change", updatePreview);
  for (let i = 0; i < statusInputs.length; i++) {
    statusInputs[i].addEventListener("change", updatePreview);
  }

  let imageUrl;
  imageInput.addEventListener("change", function () {
    const preview = document.getElementById("preview-image");
    const placeholder = document.getElementById("preview-placeholder");

    if (imageUrl) {
      URL.revokeObjectURL(imageUrl);
      imageUrl = undefined;
    }
    preview.hidden = true;
    preview.removeAttribute("src");
    placeholder.hidden = false;
    imageInput.setCustomValidity("");

    const file = imageInput.files[0];
    if (!file) return;

    const problem = checkImageFile(file);
    if (problem) {
      imageInput.setCustomValidity(problem);
      imageInput.reportValidity();
      return;
    }

    imageUrl = URL.createObjectURL(file);
    preview.src = imageUrl;
    preview.hidden = false;
    placeholder.hidden = true;
  });

  updatePreview();
}


/* =========================================================
   write_review.html 
   ========================================================= */
function setupReviewForm() {
  const starButtons = document.querySelectorAll("#rating-stars button");
  if (starButtons.length === 0) return;

  const ratingValue = document.getElementById("rating-value");
  const ratingText = document.getElementById("rating-text");
  const ratingLabels = [
    "",
    "Didn't like it",
    "Could be better",
    "It was okay",
    "Really liked it",
    "Loved it"
  ];

  function setRating(value) {
    ratingValue.value = value;
    starButtons.forEach(function (button) {
      button.classList.toggle("selected", Number(button.dataset.rating) <= value);
    });
    ratingText.textContent = value + "/5 " + ratingLabels[value];
  }

  starButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      setRating(Number(button.dataset.rating));
    });
  });
  setRating(Number(ratingValue.value) || 4);

  // character counter
  const reviewContent = document.getElementById("content");
  const reviewCount = document.getElementById("review-count");
  reviewContent.addEventListener("input", function () {
    reviewCount.textContent = reviewContent.value.length;
  });

  // photo preview
  const imageInput = document.getElementById("review-image");
  const imagePreview = document.getElementById("upload-preview");
  const imagePlaceholder = document.getElementById("upload-placeholder");
  let previewUrl;

  imageInput.addEventListener("change", function () {
    const file = imageInput.files[0];

    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
      previewUrl = null;
    }
    imagePreview.hidden = true;
    imagePreview.removeAttribute("src");
    imagePlaceholder.hidden = false;

    if (!file) return;

    const problem = checkImageFile(file);
    if (problem) {
      alert(problem);
      imageInput.value = "";
      return;
    }

    previewUrl = URL.createObjectURL(file);
    imagePreview.src = previewUrl;
    imagePreview.hidden = false;
    imagePlaceholder.hidden = true;
  });
}


/* =========================================================
   signup.html — password match + "Check ID" button
   ========================================================= */
function setupSignupForm() {
  const confirmation = document.getElementById("confirm-password");
  if (!confirmation) return;

  // ----- passwords must match -----
  const password = document.getElementById("password");
  function checkPasswords() {
    confirmation.setCustomValidity(
      password.value !== confirmation.value ? "Passwords do not match." : ""
    );
  }
  password.addEventListener("input", checkPasswords);
  confirmation.addEventListener("input", checkPasswords);

  // ----- Check ID: asks the server (/check_id) if the ID is free -----
  const idInput = document.getElementById("signup-id");
  const checkButton = document.getElementById("check-id");
  const idHelp = document.getElementById("id-help");
  if (!checkButton) return;

  function showIdMessage(text, kind) {
    idHelp.textContent = text;
    idHelp.className = kind === "ok" ? "msg-ok" : kind === "bad" ? "msg-bad" : "hint";
  }

  // typing a new ID clears the old result
  idInput.addEventListener("input", function () {
    showIdMessage("4–20 letters or numbers. Click Check ID to see if it's free.", "hint");
  });

  checkButton.addEventListener("click", function () {
    const id = idInput.value.trim();

    if (!/^[A-Za-z0-9]{4,20}$/.test(id)) {
      showIdMessage("ID must be 4–20 letters or numbers.", "bad");
      idInput.focus();
      return;
    }

    checkButton.disabled = true;
    showIdMessage("Checking…", "hint");

    fetch("/check_id?id=" + encodeURIComponent(id))
      .then(function (response) { return response.json(); })
      .then(function (data) {
        if (data.available) {
          showIdMessage("\"" + id + "\" is available.", "ok");
        } else {
          showIdMessage("\"" + id + "\" is already taken. Try another one.", "bad");
        }
      })
      .catch(function () {
        showIdMessage("Couldn't check right now. Your ID will be checked when you sign up.", "hint");
      })
      .finally(function () {
        checkButton.disabled = false;
      });
  });
}



/* =========================================================
   request_new.html — reference photo preview
   ========================================================= */
function setupRequestForm() {
  const imageInput = document.getElementById("request-image");
  const preview = document.getElementById("request-image-preview");
  if (!imageInput || !preview) return;

  let previewUrl;
  imageInput.addEventListener("change", function () {
    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
      previewUrl = null;
    }
    preview.hidden = true;
    preview.removeAttribute("src");
    imageInput.setCustomValidity("");

    const file = imageInput.files[0];
    if (!file) return;

    const problem = checkImageFile(file);
    if (problem) {
      imageInput.setCustomValidity(problem);
      imageInput.reportValidity();
      imageInput.value = "";
      return;
    }

    previewUrl = URL.createObjectURL(file);
    preview.src = previewUrl;
    preview.hidden = false;
  });
}


/* =========================================================
   Any form with data-confirm="..." asks "are you sure?" first
   (used for accepting, marking received and cancelling requests)
   ========================================================= */
function setupConfirmForms() {
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      if (!confirm(form.dataset.confirm)) {
        event.preventDefault();
      }
    });
  });
}