const chatWindow = document.getElementById("chatWindow");
const questionInput = document.getElementById("questionInput");
const videoUrlInput = document.getElementById("videoUrl");
const sendBtn = document.getElementById("sendBtn");

function addMessage(text, type) {
  const el = document.createElement("div");
  el.className = `message ${type}`;
  el.textContent = text;
  chatWindow.appendChild(el);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

async function sendQuestion() {
  const url = videoUrlInput.value.trim();
  const question = questionInput.value.trim();

  if (!url) {
    addMessage("Please paste a YouTube video URL first.", "error");
    return;
  }
  if (!question) return;

  addMessage(question, "user");
  questionInput.value = "";
  sendBtn.disabled = true;
  addMessage("Thinking...", "bot");

  try {
    const res = await fetch("/youtube_qa", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url, question }),
    });

    const data = await res.json();
    // Remove the "Thinking..." placeholder
    chatWindow.removeChild(chatWindow.lastChild);

    if (!res.ok) {
      addMessage(data.detail || "Something went wrong.", "error");
    } else {
      addMessage(data.answer, "bot");
    }
  } catch (err) {
    chatWindow.removeChild(chatWindow.lastChild);
    addMessage("Network error: " + err.message, "error");
  } finally {
    sendBtn.disabled = false;
  }
}

sendBtn.addEventListener("click", sendQuestion);
questionInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") sendQuestion();
});
