function getCookie(name) {
  const cookies = document.cookie ? document.cookie.split("; ") : [];
  for (const cookie of cookies) {
    const [key, value] = cookie.split("=");
    if (key === name) return decodeURIComponent(value);
  }
  return "";
}

function appendMessage(log, text, type) {
  const node = document.createElement("div");
  node.className = `chat-message ${type}`;
  node.textContent = text;
  log.appendChild(node);
  log.scrollTop = log.scrollHeight;
}

document.addEventListener("DOMContentLoaded", () => {
  const chat = document.querySelector("[data-chat]");
  if (!chat) return;

  const form = chat.querySelector("[data-chat-form]");
  const log = chat.querySelector("[data-chat-log]");
  const input = form.querySelector("input[name='message']");
  const button = form.querySelector("button");

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const message = input.value.trim();
    if (!message) return;

    appendMessage(log, message, "user");
    input.value = "";
    input.disabled = true;
    button.disabled = true;
    appendMessage(log, "Checking the approved site knowledge...", "bot");

    try {
      const response = await fetch("/api/chat/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": getCookie("csrftoken"),
        },
        body: JSON.stringify({ message }),
      });
      const payload = await response.json();
      const pending = log.lastElementChild;
      if (pending && pending.textContent === "Checking the approved site knowledge...") {
        pending.remove();
      }
      appendMessage(log, payload.answer || payload.error || "Please use the contact form and we will follow up.", "bot");
    } catch (error) {
      const pending = log.lastElementChild;
      if (pending && pending.textContent === "Checking the approved site knowledge...") {
        pending.remove();
      }
      appendMessage(log, "The assistant is not available just now. Please use the contact form.", "bot");
    } finally {
      input.disabled = false;
      button.disabled = false;
      input.focus();
    }
  });
});
