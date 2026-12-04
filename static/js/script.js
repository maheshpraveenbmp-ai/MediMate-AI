
const chatForm = document.getElementById("chatForm");
const userInput = document.getElementById("userInput");
const chatMessages = document.getElementById("chatMessages");

let conversation = [];

function addMessage(message, sender) {
    const wrapper = document.createElement("div");
    wrapper.className = sender === "user" ? "user-message" : "bot-message";

    if (sender === "bot") {
        const avatar = document.createElement("div");
        avatar.className = "bot-avatar";
        avatar.innerHTML = '<i class="fa-solid fa-heart-pulse"></i>';
        wrapper.appendChild(avatar);
    }

    const content = document.createElement("div");
    content.className = "message-content";

    const heading = document.createElement("strong");
    heading.textContent = sender === "user" ? "You" : "MediMate AI";

    const paragraph = document.createElement("p");
    paragraph.textContent = message;

    content.appendChild(heading);
    content.appendChild(paragraph);
    wrapper.appendChild(content);

    chatMessages.appendChild(wrapper);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return paragraph;
}

chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const message = userInput.value.trim();

    if (!message) return;

    addMessage(message, "user");
    conversation.push({ role: "user", content: message });

    userInput.value = "";

    const loading = addMessage("Thinking...", "bot");

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                messages: conversation
            })
        });

        const data = await response.json();

        loading.textContent = data.reply || data.error || "No response received.";

        if (data.reply) {
            conversation.push({
                role: "assistant",
                content: data.reply
            });
        }

    } catch (error) {
        loading.textContent =
            "Unable to connect to MediMate AI. Please try again.";
    }
});
