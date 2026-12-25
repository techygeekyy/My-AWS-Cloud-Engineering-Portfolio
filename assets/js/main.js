/**
 * Template Name: Craftivo
 * Template URL: https://bootstrapmade.com/craftivo-bootstrap-portfolio-template/
 * Updated: Oct 04 2025 with Bootstrap v5.3.8
 * Author: BootstrapMade.com
 * License: https://bootstrapmade.com/license/
 */

(function () {
  "use strict";

  /**
   * Apply .scrolled class to the body as the page is scrolled down
   */
  function toggleScrolled() {
    const selectBody = document.querySelector("body");
    const selectHeader = document.querySelector("#header");
    if (
      !selectHeader.classList.contains("scroll-up-sticky") &&
      !selectHeader.classList.contains("sticky-top") &&
      !selectHeader.classList.contains("fixed-top")
    )
      return;
    window.scrollY > 100
      ? selectBody.classList.add("scrolled")
      : selectBody.classList.remove("scrolled");
  }

  document.addEventListener("scroll", toggleScrolled);
  window.addEventListener("load", toggleScrolled);

  /**
   * Mobile nav toggle
   */
  const mobileNavToggleBtn = document.querySelector(".mobile-nav-toggle");

  function mobileNavToogle() {
    document.querySelector("body").classList.toggle("mobile-nav-active");
    mobileNavToggleBtn.classList.toggle("bi-list");
    mobileNavToggleBtn.classList.toggle("bi-x");
  }
  if (mobileNavToggleBtn) {
    mobileNavToggleBtn.addEventListener("click", mobileNavToogle);
  }

  /**
   * Hide mobile nav on same-page/hash links
   */
  document.querySelectorAll("#navmenu a").forEach((navmenu) => {
    navmenu.addEventListener("click", () => {
      if (document.querySelector(".mobile-nav-active")) {
        mobileNavToogle();
      }
    });
  });

  /**
   * Toggle mobile nav dropdowns
   */
  document.querySelectorAll(".navmenu .toggle-dropdown").forEach((navmenu) => {
    navmenu.addEventListener("click", function (e) {
      e.preventDefault();
      this.parentNode.classList.toggle("active");
      this.parentNode.nextElementSibling.classList.toggle("dropdown-active");
      e.stopImmediatePropagation();
    });
  });

  /**
   * Preloader
   */
  const preloader = document.querySelector("#preloader");
  if (preloader) {
    window.addEventListener("load", () => {
      preloader.remove();
    });
  }

  /**
   * Scroll top button
   */
  let scrollTop = document.querySelector(".scroll-top");

  function toggleScrollTop() {
    if (scrollTop) {
      window.scrollY > 100
        ? scrollTop.classList.add("active")
        : scrollTop.classList.remove("active");
    }
  }
  if (scrollTop) {
    scrollTop.addEventListener("click", (e) => {
      e.preventDefault();
      window.scrollTo({
        top: 0,
        behavior: "smooth",
      });
    });
  }

  window.addEventListener("load", toggleScrollTop);
  document.addEventListener("scroll", toggleScrollTop);

  /**
   * Animation on scroll function and init
   */
  function aosInit() {
    AOS.init({
      duration: 600,
      easing: "ease-in-out",
      once: true,
      mirror: false,
    });
  }
  window.addEventListener("load", aosInit);

  /**
   * Init typed.js
   */
  const selectTyped = document.querySelector(".typed");
  if (selectTyped) {
    let typed_strings = selectTyped.getAttribute("data-typed-items");
    typed_strings = typed_strings.split(",");
    new Typed(".typed", {
      strings: typed_strings,
      loop: true,
      typeSpeed: 40,
      backSpeed: 15,
      backDelay: 600,
    });
  }

  /**
   * Animate the skills items on reveal
   */
  let skillsAnimation = document.querySelectorAll(".skills-animation");
  skillsAnimation.forEach((item) => {
    new Waypoint({
      element: item,
      offset: "80%",
      handler: function (direction) {
        let progress = item.querySelectorAll(".progress .progress-bar");
        progress.forEach((el) => {
          el.style.width = el.getAttribute("aria-valuenow") + "%";
        });
      },
    });
  });

  /**Initiates Glightbox */
  if (typeof GLightbox !== "undefined") {
    const glightbox = GLightbox({
      selector: ".glightbox",
    });
  }

  /**
   * Init isotope layout and filters
   */
  document.querySelectorAll(".isotope-layout").forEach(function (isotopeItem) {
    let layout = isotopeItem.getAttribute("data-layout") ?? "masonry";
    let filter = isotopeItem.getAttribute("data-default-filter") ?? "*";
    let sort = isotopeItem.getAttribute("data-sort") ?? "original-order";

    let initIsotope;
    imagesLoaded(isotopeItem.querySelector(".isotope-container"), function () {
      initIsotope = new Isotope(
        isotopeItem.querySelector(".isotope-container"),
        {
          itemSelector: ".isotope-item",
          layoutMode: layout,
          filter: filter,
          sortBy: sort,
        },
      );
    });

    isotopeItem
      .querySelectorAll(".isotope-filters li")
      .forEach(function (filters) {
        filters.addEventListener(
          "click",
          function () {
            isotopeItem
              .querySelector(".isotope-filters .filter-active")
              .classList.remove("filter-active");
            this.classList.add("filter-active");
            initIsotope.arrange({
              filter: this.getAttribute("data-filter"),
            });
            if (typeof aosInit === "function") {
              aosInit();
            }
          },
          false,
        );
      });
  });

  /**
   * Init swiper sliders
   */
  function initSwiper() {
    document.querySelectorAll(".init-swiper").forEach(function (swiperElement) {
      let config = JSON.parse(
        swiperElement.querySelector(".swiper-config").innerHTML.trim(),
      );

      if (swiperElement.classList.contains("swiper-tab")) {
        initSwiperWithCustomPagination(swiperElement, config);
      } else {
        new Swiper(swiperElement, config);
      }
    });
  }

  window.addEventListener("load", initSwiper);

  /**
   * Correct scrolling position upon page load for URLs containing hash links.
   */
  window.addEventListener("load", function (e) {
    if (window.location.hash) {
      if (document.querySelector(window.location.hash)) {
        setTimeout(() => {
          let section = document.querySelector(window.location.hash);
          let scrollMarginTop = getComputedStyle(section).scrollMarginTop;
          window.scrollTo({
            top: section.offsetTop - parseInt(scrollMarginTop),
            behavior: "smooth",
          });
        }, 100);
      }
    }
  });

  /**
   * Navmenu Scrollspy
   */
  let navmenulinks = document.querySelectorAll(".navmenu a");

  function navmenuScrollspy() {
    navmenulinks.forEach((navmenulink) => {
      if (!navmenulink.hash) return;
      let section = document.querySelector(navmenulink.hash);
      if (!section) return;
      let position = window.scrollY + 200;
      if (
        position >= section.offsetTop &&
        position <= section.offsetTop + section.offsetHeight
      ) {
        document
          .querySelectorAll(".navmenu a.active")
          .forEach((link) => link.classList.remove("active"));
        navmenulink.classList.add("active");
      } else {
        navmenulink.classList.remove("active");
      }
    });
  }
  window.addEventListener("load", navmenuScrollspy);
  document.addEventListener("scroll", navmenuScrollspy);
})();

/* ── Disable right click on all videos ── */
document.querySelectorAll("video").forEach((video) => {
  video.addEventListener("contextmenu", (e) => e.preventDefault());
});

/* ── Video Play Button Logic ── */
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("video").forEach((video) => {
    // Hide Play (▶) while playing
    video.addEventListener("play", () => {
      if (video.parentElement.classList.contains("custom-video-box")) {
        video.parentElement.classList.add("is-playing");
      }
    });

    // Return Play (▶) button when pause
    video.addEventListener("pause", () => {
      if (video.parentElement.classList.contains("custom-video-box")) {
        video.parentElement.classList.remove("is-playing");
      }
    });
  });
});

// Google reCAPTCHA
var resumeForm = document.getElementById("resumeForm");
if (resumeForm) {
  resumeForm.addEventListener("submit", function (event) {
    var recaptchaResponse = grecaptcha.getResponse();
    if (recaptchaResponse.length === 0) {
      event.preventDefault();
      alert("Please check the 'I'm not a robot' box before submitting!");
    }
  });
}


// ==========================================
// 🔊 Amazon Polly Neural Voice (On-Demand)
// ==========================================
const POLLY_API_URL = "https://10f1onllhh.execute-api.us-east-1.amazonaws.com/speak";
let currentPollyAudio = null;

// Feature flag: set to true when you want to enable Amazon Polly voice playback
const ENABLE_POLLY_VOICE = false;

function createPollyControlBar(text) {
  const bar = document.createElement("div");
  bar.style.cssText = "margin-top:6px; display:flex; gap:8px; align-items:center;";

  const listenBtn = document.createElement("button");
  listenBtn.type = "button";
  listenBtn.textContent = "▶ Listen";
  listenBtn.style.cssText = "background:#f59e0b; color:#111827; border:none; border-radius:14px; padding:4px 12px; cursor:pointer; font-size:11px; font-weight:600; box-shadow:0 2px 6px rgba(0,0,0,0.3);";



  const stopBtn = document.createElement("button");
  stopBtn.type = "button";
  stopBtn.textContent = "⏹ Stop";
  stopBtn.style.cssText = "display:none; background:#ef4444; color:#fff; border:none; border-radius:14px; padding:4px 12px; cursor:pointer; font-size:11px; font-weight:600;";


  const resetButtons = () => {
    listenBtn.textContent = "▶ Listen";
    listenBtn.disabled = false;
    stopBtn.style.display = "none";
  };

  listenBtn.addEventListener("click", async () => {
    // Pause any currently playing audio
    if (currentPollyAudio) {
      currentPollyAudio.pause();
      currentPollyAudio.currentTime = 0;
      currentPollyAudio = null;
    }

    listenBtn.textContent = "⏳ Loading...";
    listenBtn.disabled = true;

    try {
      const res = await fetch(POLLY_API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: text }),
      });

      const data = await res.json();
      if (!res.ok || !data.audio_base64) {
        throw new Error(data.error || "No audio returned");
      }

      const audio = new Audio("data:audio/mp3;base64," + data.audio_base64);
      currentPollyAudio = audio;
      stopBtn.style.display = "inline-block";
      listenBtn.textContent = "🔊 Playing...";
      listenBtn.disabled = true;

      audio.play();

      audio.onended = () => {
        currentPollyAudio = null;
        resetButtons();
      };
    } catch (err) {
      console.error("Polly error:", err);
      listenBtn.textContent = "⚠️ Failed";
      listenBtn.disabled = false;
      stopBtn.style.display = "none";
    }
  });

  stopBtn.addEventListener("click", () => {
    if (currentPollyAudio) {
      currentPollyAudio.pause();
      currentPollyAudio.currentTime = 0;
      currentPollyAudio = null;
    }
    resetButtons();
  });

  bar.appendChild(listenBtn);
  bar.appendChild(stopBtn);
  return bar;
}


// ==========================================
// 🎤 Free Voice-to-Text Mic (Production Clean)
// ==========================================
function initVoiceMic() {
  const micBtn = document.getElementById("mic-btn");
  const inputBox = document.getElementById("userInput"); // Real chat input field ID

  if (!micBtn || !inputBox) return;

  const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

  // Hide button if browser does not support Web Speech API
  if (!SpeechRecognition) {
    micBtn.style.display = "none";
    return;
  }

  const recognition = new SpeechRecognition();
  recognition.lang = "en-US";
  recognition.interimResults = true;
  recognition.continuous = false;
  recognition.maxAlternatives = 1;

  let isListening = false;

  micBtn.addEventListener("click", () => {
    if (isListening) {
      recognition.stop();
      return;
    }
    try {
      recognition.start();
    } catch (e) {
      // Ignore duplicate start calls
    }
  });

    recognition.onstart = () => {
    isListening = true;
    micBtn.title = "Listening... click to stop";
    micBtn.classList.add("listening");
  };

  recognition.onresult = (event) => {
    let finalTranscript = "";
    let interimTranscript = "";

    for (let i = event.resultIndex; i < event.results.length; i++) {
      const text = event.results[i][0].transcript;
      if (event.results[i].isFinal) {
        finalTranscript += text;
      } else {
        interimTranscript += text;
      }
    }

    inputBox.value = (finalTranscript || interimTranscript).trim();
    inputBox.focus();
  };

  recognition.onerror = (event) => {
    if (event.error === "not-allowed") {
      alert("Microphone permission is blocked. Please allow it from the browser address bar lock icon.");
    }
  };

  recognition.onend = () => {
    isListening = false;
    micBtn.title = "Speak to type";
    micBtn.classList.remove("listening");
  };
}

// Initialize on page load
document.addEventListener("DOMContentLoaded", initVoiceMic);

/**
 * Render an Inline Interview Booking Card inside #chatBody
 * Automatically populates #userInput and triggers #sendBtn
 */
function renderInterviewBookingCard() {
  const chatBody = document.getElementById("chatBody");
  if (!chatBody) return;

  // Prevent duplicate open cards if user clicks/types twice
  const existingCard = chatBody.querySelector(".booking-card");
  if (existingCard) {
    existingCard.scrollIntoView({ behavior: "smooth", block: "end" });
    return;
  }

  // Default minimum date = tomorrow
  const tomorrow = new Date();
  tomorrow.setDate(tomorrow.getDate() + 1);
  const minDateISO = tomorrow.toISOString().split("T")[0];

  const card = document.createElement("div");
  card.className = "booking-card";
  card.innerHTML = `
    <div class="booking-card-header">
      <h4>Schedule an Interview</h4>
      <p>Amol Raut • AWS Cloud &amp; DevOps Engineer</p>
    </div>
    <div class="booking-card-body">
      <div class="booking-field">
        <label for="bk-email">Recruiter Email *</label>
        <input type="email" id="bk-email" placeholder="hr@company.com" required />
      </div>

      <div class="booking-field">
        <label for="bk-date">Preferred Date *</label>
        <input type="date" id="bk-date" min="${minDateISO}" value="${minDateISO}" required />
      </div>

      <div class="booking-field">
        <label>Select Time Slot (IST) *</label>
        <div class="slot-grid">
          <button type="button" class="slot-btn" data-time="10:00 AM">10:00 AM</button>
          <button type="button" class="slot-btn active" data-time="12:00 PM">12:00 PM</button>
          <button type="button" class="slot-btn" data-time="2:00 PM">2:00 PM</button>
          <button type="button" class="slot-btn" data-time="4:00 PM">4:00 PM</button>
        </div>
                <div class="booking-row" style="grid-template-columns: 1fr 1fr 1fr; margin-top: 8px;">
          <select id="bk-hour" class="time-select">
            <option value="01">01</option>
            <option value="02">02</option>
            <option value="03">03</option>
            <option value="04">04</option>
            <option value="05">05</option>
            <option value="06">06</option>
            <option value="07">07</option>
            <option value="08">08</option>
            <option value="09">09</option>
            <option value="10">10</option>
            <option value="11" selected>11</option>
            <option value="12">12</option>
          </select>
          <select id="bk-min" class="time-select">
            <option value="00">00</option>
            <option value="15">15</option>
            <option value="30" selected>30</option>
            <option value="45">45</option>
          </select>
          <select id="bk-period" class="time-select">
            <option value="AM" selected>AM</option>
            <option value="PM">PM</option>
          </select>
        </div>

      </div>



      <div class="booking-row">
        <div class="booking-field">
          <label for="bk-name">Your Name</label>
          <input type="text" id="bk-name" placeholder="Optional" />
        </div>
        <div class="booking-field">
          <label for="bk-company">Company</label>
          <input type="text" id="bk-company" placeholder="Optional" />
        </div>
      </div>

      <p class="booking-error" id="bk-error"></p>
      <button type="button" class="booking-submit-btn">Confirm Interview</button>
    </div>
  `;

      // Time slot + custom AM/PM dropdown sync
  let selectedTime = "11:30 AM";
  const slotButtons = card.querySelectorAll(".slot-btn");
  const hourSelect = card.querySelector("#bk-hour");
  const minSelect = card.querySelector("#bk-min");
  const periodSelect = card.querySelector("#bk-period");

  // Update selectedTime whenever any dropdown changes
  function updateFromDropdowns() {
    slotButtons.forEach((b) => b.classList.remove("active"));
    const h = parseInt(hourSelect.value, 10);
    selectedTime = `${h}:${minSelect.value} ${periodSelect.value}`;
  }

  hourSelect.addEventListener("change", updateFromDropdowns);
  minSelect.addEventListener("change", updateFromDropdowns);
  periodSelect.addEventListener("change", updateFromDropdowns);

  // Clicking a quick slot button updates the dropdowns too
  slotButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      slotButtons.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      selectedTime = btn.dataset.time;

      const [timePart, period] = selectedTime.split(" ");
      const [hh, mm] = timePart.split(":");
      hourSelect.value = hh.padStart(2, "0");
      minSelect.value = mm.padStart(2, "0");
      periodSelect.value = period;
    });
  });



  // Submit handler
  const submitBtn = card.querySelector(".booking-submit-btn");
  const errorBox = card.querySelector("#bk-error");

  submitBtn.addEventListener("click", () => {
    const email = card.querySelector("#bk-email").value.trim();
    const dateISO = card.querySelector("#bk-date").value;
    const hrName = card.querySelector("#bk-name").value.trim();
    const company = card.querySelector("#bk-company").value.trim();

    if (!email || !email.includes("@")) {
      errorBox.textContent = "Please enter a valid recruiter email.";
      errorBox.style.display = "block";
      return;
    }
    if (!dateISO) {
      errorBox.textContent = "Please pick an interview date.";
      errorBox.style.display = "block";
      return;
    }

    errorBox.style.display = "none";

    // Convert YYYY-MM-DD -> DD-MM-YYYY
    const [yyyy, mm, dd] = dateISO.split("-");
    const formattedDate = `${dd}-${mm}-${yyyy}`;

    let bookingPrompt = `Please schedule an interview for email ${email} on ${formattedDate} at ${selectedTime} IST.`;
    if (hrName) bookingPrompt += ` Recruiter name: ${hrName}.`;
    if (company) bookingPrompt += ` Company: ${company}.`;

    // Show confirmation state inside the card
    card.querySelector(".booking-card-body").innerHTML = `
      <div class="booking-success-box">
        <strong>Request Sent! ✅</strong><br/>
        Email: ${email}<br/>
        Date: ${formattedDate} • ${selectedTime} IST
      </div>
    `;

    // Automatically fill #userInput and click #sendBtn
    const userInput = document.getElementById("userInput");
    const sendBtn = document.getElementById("sendBtn");
    if (userInput && sendBtn) {
      userInput.value = bookingPrompt;
      sendBtn.click();
    }
  });

  chatBody.appendChild(card);
  chatBody.scrollTop = chatBody.scrollHeight;
}
