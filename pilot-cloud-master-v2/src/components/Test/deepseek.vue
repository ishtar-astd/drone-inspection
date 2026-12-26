<template>
  <div class="chat-container">
    <h1>Chat with DeepSeek</h1>
    <div class="chat-box">
      <div v-for="message in messages" :key="message.id" class="message">
        <p :class="{ 'user-message': message.role === 'user', 'assistant-message': message.role === 'assistant' }">
          {{ message.content }}
        </p>
      </div>
    </div>
    <div class="input-container">
      <input v-model="userInput" placeholder="Type your message" @keyup.enter="sendMessage" />
      <button @click="sendMessage">Send</button>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
const messages = ref([]);
const userInput = ref("");

async function sendMessage() {
  if (!userInput.value.trim()) return;

  // 添加用户消息
  messages.value.push({
    id: Date.now(),
    role: "user",
    content: userInput.value,
  });

  try {
    // 发送请求到 DeepSeek API
    const response = await fetch('/local-api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
      messages: [
        ...messages.value,
        { role: "system", content: "You are a helpful assistant." },
      ],
      model: "deepseek-chat",
      }),
    });
    if (!response.ok) throw new Error('Chat unavailable');
    const completion = await response.json();

    // 添加助手消息
    messages.value.push({
      id: Date.now() + 1,
      role: "assistant",
      content: completion.choices[0].message.content,
    });
  } catch (error) {
    console.error("Error:", error);
    messages.value.push({
      id: Date.now() + 1,
      role: "assistant",
      content: "Sorry, something went wrong.",
    });
  }

  userInput.value = ""; // 清空输入框
}
</script>

<style scoped>
.chat-container {
  max-width: 600px;
  margin: 0 auto;
  padding: 20px;
  border: 1px solid #ccc;
  border-radius: 8px;
  background-color: #f9f9f9;
}

.chat-box {
  height: 300px;
  overflow-y: auto;
  margin-bottom: 10px;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 8px;
}

.message {
  margin-bottom: 10px;
}

.user-message {
  text-align: right;
  color: #007bff;
}

.assistant-message {
  text-align: left;
  color: #28a745;
}

.input-container {
  display: flex;
  justify-content: space-between;
}

input {
  flex: 1;
  padding: 10px;
  border: 1px solid #ccc;
  border-radius: 4px;
}

button {
  padding: 10px 20px;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

button:hover {
  background-color: #0056b3;
}
</style>