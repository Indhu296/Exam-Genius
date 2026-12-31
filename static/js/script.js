document.addEventListener("DOMContentLoaded", () => {
  const menuToggle = document.querySelector(".menu-toggle");
  const mainNav = document.querySelector(".main-nav");
  if (menuToggle && mainNav) {
    menuToggle.addEventListener("click", () => {
      const open = mainNav.classList.toggle("open");
      menuToggle.setAttribute("aria-expanded", String(open));
    });
  }

  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (!window.confirm(form.dataset.confirm)) event.preventDefault();
    });
  });

  const questionCards = [...document.querySelectorAll(".exam-question")];
  if (!questionCards.length) return;
  const counter = document.querySelector("#question-counter");
  const progress = document.querySelector("#exam-progress");
  const prev = document.querySelector("#prev-question");
  const next = document.querySelector("#next-question");
  const submit = document.querySelector("#submit-exam");
  const navButtons = [...document.querySelectorAll(".question-nav-button")];
  let current = 0;

  function showQuestion(index) {
    current = Math.max(0, Math.min(index, questionCards.length - 1));
    questionCards.forEach((card, cardIndex) => { card.hidden = cardIndex !== current; });
    navButtons.forEach((button, buttonIndex) => {
      button.classList.toggle("current", buttonIndex === current);
      button.classList.toggle("answered", Boolean(questionCards[buttonIndex].querySelector("input:checked")));
    });
    counter.textContent = `Question ${current + 1} of ${questionCards.length}`;
    progress.style.width = `${((current + 1) / questionCards.length) * 100}%`;
    prev.disabled = current === 0;
    next.hidden = current === questionCards.length - 1;
    submit.hidden = current !== questionCards.length - 1;
  }

  prev.addEventListener("click", () => showQuestion(current - 1));
  next.addEventListener("click", () => showQuestion(current + 1));
  navButtons.forEach((button) => button.addEventListener("click", () => showQuestion(Number(button.dataset.jump))));
  questionCards.forEach((card) => card.querySelectorAll("input").forEach((input) => {
    input.addEventListener("change", () => showQuestion(current));
  }));
  showQuestion(0);

  const timer = document.querySelector("#exam-timer");
  let seconds = Number(timer.dataset.seconds);
  const updateTimer = () => {
    const minutes = Math.floor(seconds / 60);
    const remainder = seconds % 60;
    timer.textContent = `${String(minutes).padStart(2, "0")}:${String(remainder).padStart(2, "0")}`;
    timer.classList.toggle("timer-low", seconds <= 60);
    if (seconds <= 0) {
      document.querySelector("#exam-form").requestSubmit();
      return;
    }
    seconds -= 1;
    window.setTimeout(updateTimer, 1000);
  };
  updateTimer();
});
